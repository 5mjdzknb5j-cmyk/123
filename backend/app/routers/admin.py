import asyncio
import json
import secrets
import uuid
from datetime import date as date_cls, datetime, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select, update, delete, text, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db, async_session
from ..config import settings
from ..services.notification import notify_order_status_changed
from ..auth import get_current_admin, verify_password, create_token, hash_password
from ..models import (
    Admin, Order, Plan, PlanFeature, Cycle, Menu,
    RedeemCode, RedeemUsage, User, UserAddress, SiteContent, DeliveryArea, SmsConfig, Driver, Dish,
    DeliveryDay, BatchOperation,
)
from ..services.delivery_schedule import (
    activate_if_paid,
    activate_order,
    apply_pause,
    create_batch_operation,
    delivery_target_days,
    ensure_delivery_schedule,
    format_ymd,
    mark_delivery_day_status,
    parse_ymd,
    restore_batch_operation,
    row_dict as schedule_row_dict,
    snapshot_orders_and_days,
    sync_order_progress,
    week_start_for,
)
from ..sms.crypto import encrypt_credentials, decrypt_credentials
from ..sms import send_sms
from ..schemas.auth import LoginRequest
from ..utils import normalize_phone, is_valid_phone
from ..security import rate_limit

router = APIRouter(prefix="/api/admin")


def _row_dict(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


REDEEM_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
ORDER_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _gen_code(prefix: str = "") -> str:
    clean_prefix = "".join(ch for ch in (prefix or "").upper() if ch.isalnum())
    token = "".join(secrets.choice(REDEEM_ALPHABET) for _ in range(12))
    body = "FS-" + "-".join(token[i:i + 4] for i in range(0, len(token), 4))
    return f"{clean_prefix}-{body}" if clean_prefix else body


def _redeem_remark(body: dict) -> Optional[str]:
    return body.get("remark") or body.get("note")


def _redeem_amount(body: dict) -> Decimal:
    raw = body.get("amount", 0) or 0
    return Decimal(str(raw))


async def _max_discount_for_payload(body: dict, db: AsyncSession) -> Optional[Decimal]:
    applies_to = body.get("applies_to", "all")
    q = select(Plan.price).where(Plan.is_active == 1)
    if applies_to and applies_to != "all":
        q = q.where(Plan.code == applies_to)
    rows = (await db.execute(q)).scalars().all()
    if not rows:
        return None
    return min(Decimal(str(price or 0)) for price in rows)


async def _validate_redeem_payload(body: dict, db: AsyncSession) -> Optional[str]:
    if body.get("type") != "discount":
        return None
    amount = _redeem_amount(body)
    if amount <= 0:
        return "折扣券需要填写大于 0 的抵扣金额"
    max_discount = await _max_discount_for_payload(body, db)
    if max_discount is None:
        return "适用套餐不存在"
    if amount > max_discount:
        return f"抵扣金额不能超过该适用套餐价格 ${max_discount}"
    return None


def _parse_expires_at(value) -> Optional[datetime]:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
    return None


def _gen_order_no() -> str:
    now = datetime.now()
    token = "".join(secrets.choice(ORDER_ALPHABET) for _ in range(5))
    return f"FS-{now.strftime('%y%m%d')}-{token}"


async def _new_order_no(db: AsyncSession, used: Optional[set[str]] = None) -> str:
    used = used or set()
    for _ in range(20):
        order_no = _gen_order_no()
        if order_no in used:
            continue
        exists = (await db.execute(select(Order.id).where(Order.order_no == order_no))).scalar_one_or_none()
        if not exists:
            used.add(order_no)
            return order_no
    raise RuntimeError("Unable to allocate order number")


async def _monthly_cycles_from_start(db: AsyncSession, start_cycle: Cycle) -> Optional[list[Cycle]]:
    rows = (await db.execute(
        select(Cycle).where(Cycle.plan_code == "monthly", Cycle.is_open == 1)
        .order_by(Cycle.start_date)
    )).scalars().all()
    idx = next((i for i, c in enumerate(rows) if c.id == start_cycle.id), None)
    if idx is None:
        return None
    selected = rows[idx:idx + 4]
    if len(selected) < 4:
        return None
    for i in range(1, 4):
        prev_start = datetime.strptime(selected[i - 1].start_date, "%Y-%m-%d")
        curr_start = datetime.strptime(selected[i].start_date, "%Y-%m-%d")
        if (curr_start - prev_start).days != 7:
            return None
    return selected


# ============ 登录 ============
@router.post("/login")
async def login(request: Request, body: LoginRequest, db: AsyncSession = Depends(get_db)):
    rate_limit(
        request,
        "admin-login",
        body.username,
        limit=8,
        window_seconds=300,
        block_seconds=900,
    )
    a = (await db.execute(select(Admin).where(Admin.username == body.username))).scalar_one_or_none()
    if not a or not verify_password(body.password, a.password):
        return {"ok": False, "msg": "账号或密码错误"}
    token = create_token(
        {"sub": str(a.id), "type": "admin", "role": a.role, "username": a.username},
        expires_hours=settings.ADMIN_TOKEN_HOURS,
    )
    return {"ok": True, "data": {"token": token, "role": a.role, "username": a.username}}


# ============ 数据看板 ============
@router.get("/dashboard", dependencies=[Depends(get_current_admin)])
async def dashboard(db: AsyncSession = Depends(get_db)):
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    week_start_date = now.date() - timedelta(days=now.weekday())
    week_end_date = week_start_date + timedelta(days=7)
    month_start_date = now.date().replace(day=1)
    if month_start_date.month == 12:
        month_end_date = month_start_date.replace(year=month_start_date.year + 1, month=1)
    else:
        month_end_date = month_start_date.replace(month=month_start_date.month + 1)
    next_week = (now + timedelta(days=7)).strftime("%Y-%m-%d")
    delivery_until = (now + timedelta(days=14)).strftime("%Y-%m-%d")
    order_since = (now - timedelta(days=13)).strftime("%Y-%m-%d")
    totals = (await db.execute(text("""
        SELECT
            COALESCE(SUM(CASE WHEN status!='cancelled' AND pay_status!='refunded' THEN 1 ELSE 0 END), 0) AS total_orders,
            COALESCE(SUM(CASE WHEN pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END), 0) AS revenue_paid,
            COALESCE(SUM(CASE WHEN pay_status='cash_due' AND status NOT IN ('cancelled') THEN amount ELSE 0 END), 0) AS cash_due,
            COALESCE(SUM(CASE WHEN pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN 1 ELSE 0 END), 0) AS paid_orders,
            COALESCE(SUM(CASE WHEN pay_status='cash_due' AND status NOT IN ('cancelled') THEN 1 ELSE 0 END), 0) AS cash_due_orders,
            COALESCE(SUM(CASE WHEN plan_code='weekly' AND status!='cancelled' AND pay_status!='refunded' THEN 1 ELSE 0 END), 0) AS weekly_orders,
            COALESCE(SUM(CASE WHEN plan_code='monthly' AND status!='cancelled' AND pay_status!='refunded' THEN 1 ELSE 0 END), 0) AS monthly_orders,
            COALESCE(SUM(CASE WHEN status='submitted' THEN 1 ELSE 0 END), 0) AS pending_orders,
            COALESCE(SUM(CASE WHEN status='active' THEN 1 ELSE 0 END), 0) AS active_orders,
            COALESCE(SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END), 0) AS completed_orders,
            COALESCE(SUM(CASE WHEN status='cancelled' THEN 1 ELSE 0 END), 0) AS cancelled_orders,
            COALESCE(SUM(CASE WHEN status='exception' THEN 1 ELSE 0 END), 0) AS exception_orders,
            COALESCE(SUM(CASE WHEN pay_status='refunded' THEN 1 ELSE 0 END), 0) AS refunded_orders,
            COALESCE(SUM(CASE WHEN pay_status='refunded' THEN CASE WHEN refund_amount IS NOT NULL AND refund_amount > 0 THEN refund_amount ELSE amount END ELSE 0 END), 0) AS refunded_amount,
            COALESCE(SUM(CASE WHEN DATE(created_at)=:today THEN 1 ELSE 0 END), 0) AS today_new_orders,
            COALESCE(SUM(CASE WHEN pay_status='refunded' AND DATE(COALESCE(refunded_at, updated_at))=:today THEN 1 ELSE 0 END), 0) AS today_refunded_orders,
            COALESCE(SUM(CASE WHEN pay_status='refunded' AND DATE(COALESCE(refunded_at, updated_at))=:today THEN CASE WHEN refund_amount IS NOT NULL AND refund_amount > 0 THEN refund_amount ELSE amount END ELSE 0 END), 0) AS today_refunded_amount
        FROM orders
        WHERE parent_order_id IS NULL
    """), {"today": today})).mappings().first()

    async def load_period_summary(start: Optional[str] = None, end: Optional[str] = None) -> dict:
        created_filter = ""
        params: dict = {}
        if start and end:
            created_filter = "AND DATE(created_at) >= :start AND DATE(created_at) < :end"
            params = {"start": start, "end": end}
        row = (await db.execute(text(f"""
            SELECT
                COALESCE(SUM(CASE WHEN status!='cancelled' AND pay_status!='refunded' THEN 1 ELSE 0 END), 0) AS valid_orders,
                COALESCE(SUM(CASE WHEN status='submitted' THEN 1 ELSE 0 END), 0) AS pending_orders,
                COALESCE(SUM(CASE WHEN status='active' THEN 1 ELSE 0 END), 0) AS active_orders,
                COALESCE(SUM(CASE WHEN pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN 1 ELSE 0 END), 0) AS paid_orders,
                COALESCE(SUM(CASE WHEN pay_status='cash_due' AND status!='cancelled' THEN 1 ELSE 0 END), 0) AS cash_due_orders,
                COALESCE(SUM(CASE WHEN pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END), 0) AS revenue_paid,
                COALESCE(SUM(CASE WHEN pay_status='paid' AND pay_method='stripe' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END), 0) AS stripe_paid,
                COALESCE(SUM(CASE WHEN pay_status='paid' AND pay_method IN ('cash','transfer','payid','wechat','alipay','redeem','manual') AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END), 0) AS cash_paid,
                COALESCE(SUM(CASE WHEN pay_status='cash_due' AND status!='cancelled' THEN amount ELSE 0 END), 0) AS cash_due,
                COALESCE(SUM(CASE WHEN redeem_code IS NOT NULL AND redeem_code!='' AND status NOT IN ('cancelled', 'exception') THEN discount ELSE 0 END), 0) AS redeem_offset,
                COALESCE(SUM(CASE WHEN status NOT IN ('cancelled', 'exception') THEN discount ELSE 0 END), 0) AS total_discount,
                COALESCE(SUM(CASE WHEN pay_status='refunded' THEN 1 ELSE 0 END), 0) AS refunded_orders,
                COALESCE(SUM(CASE WHEN pay_status='refunded' THEN CASE WHEN refund_amount IS NOT NULL AND refund_amount > 0 THEN refund_amount ELSE amount END ELSE 0 END), 0) AS refunded_amount
            FROM orders
            WHERE parent_order_id IS NULL
              {created_filter}
        """), params)).mappings().first()
        return dict(row) if row else {}

    week_start = week_start_date.strftime("%Y-%m-%d")
    week_end = week_end_date.strftime("%Y-%m-%d")
    month_start = month_start_date.strftime("%Y-%m-%d")
    month_end = month_end_date.strftime("%Y-%m-%d")

    period_summary = {
        "week": {
            "label": "本周",
            "range": f"{week_start} 至 {(week_end_date - timedelta(days=1)).strftime('%Y-%m-%d')}",
            **(await load_period_summary(week_start, week_end)),
        },
        "month": {
            "label": "本月",
            "range": f"{month_start} 至 {(month_end_date - timedelta(days=1)).strftime('%Y-%m-%d')}",
            **(await load_period_summary(month_start, month_end)),
        },
        "total": {
            "label": "总计",
            "range": "全部有效订单",
            **(await load_period_summary()),
        },
    }

    status_counts = (await db.execute(text("""
        SELECT status, COUNT(*) AS count
        FROM orders
        WHERE parent_order_id IS NULL
        GROUP BY status
    """))).mappings().all()

    payment_counts = (await db.execute(text("""
        SELECT 'paid' AS pay_status, COUNT(*) AS count, COALESCE(SUM(amount), 0) AS amount
        FROM orders
        WHERE parent_order_id IS NULL
          AND pay_status='paid'
          AND status NOT IN ('cancelled', 'exception')
        UNION ALL
        SELECT 'cash_due' AS pay_status, COUNT(*) AS count, COALESCE(SUM(amount), 0) AS amount
        FROM orders
        WHERE parent_order_id IS NULL
          AND pay_status='cash_due'
          AND status!='cancelled'
        UNION ALL
        SELECT 'refunded' AS pay_status, COUNT(*) AS count,
          COALESCE(SUM(CASE WHEN refund_amount IS NOT NULL AND refund_amount > 0 THEN refund_amount ELSE amount END), 0) AS amount
        FROM orders
        WHERE parent_order_id IS NULL
          AND pay_status='refunded'
    """))).mappings().all()

    delivery_status = (await db.execute(text("""
        SELECT d.status, COUNT(*) AS count
        FROM delivery_days d
        JOIN orders o ON d.order_id=o.id
        WHERE d.delivery_date >= :today
          AND d.delivery_date < :next_week
          AND o.status!='cancelled'
          AND o.pay_status!='refunded'
        GROUP BY d.status
    """), {"today": today, "next_week": next_week})).mappings().all()

    delivery_trend = (await db.execute(text("""
        SELECT
          d.delivery_date AS date,
          COUNT(*) AS total,
          SUM(CASE WHEN d.status='scheduled' THEN 1 ELSE 0 END) AS scheduled,
          SUM(CASE WHEN d.status='delivered' THEN 1 ELSE 0 END) AS delivered,
          SUM(CASE WHEN d.status='exception' THEN 1 ELSE 0 END) AS exceptions,
          SUM(CASE WHEN d.status='paused' THEN 1 ELSE 0 END) AS paused
        FROM delivery_days d
        JOIN orders o ON d.order_id=o.id
        WHERE d.delivery_date >= :today
          AND d.delivery_date < :delivery_until
          AND d.status IN ('scheduled', 'delivered', 'exception', 'paused')
          AND o.status!='cancelled'
          AND o.pay_status!='refunded'
        GROUP BY d.delivery_date
        ORDER BY d.delivery_date ASC
    """), {"today": today, "delivery_until": delivery_until})).mappings().all()

    order_trend = (await db.execute(text("""
        SELECT
          DATE(created_at) AS date,
          COUNT(*) AS orders,
          SUM(CASE WHEN pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN 1 ELSE 0 END) AS paid,
          SUM(CASE WHEN pay_status='cash_due' AND status!='cancelled' THEN 1 ELSE 0 END) AS cash_due,
          SUM(CASE WHEN pay_status='refunded' THEN 1 ELSE 0 END) AS refunded
        FROM orders
        WHERE parent_order_id IS NULL
          AND DATE(created_at) >= :order_since
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) ASC
    """), {"order_since": order_since})).mappings().all()

    cycle_capacity = (await db.execute(text("""
        SELECT
          id,
          name,
          plan_code,
          start_date,
          capacity,
          ordered_count,
          CASE
            WHEN capacity > 0 THEN ROUND(ordered_count * 100.0 / capacity, 1)
            ELSE 0
          END AS usage_rate
        FROM cycles
        WHERE is_open=1
        ORDER BY start_date ASC
        LIMIT 8
    """))).mappings().all()

    upcoming = (await db.execute(text("""
        SELECT d.delivery_date AS cycle_start, COUNT(*) AS orders
        FROM delivery_days d
        JOIN orders o ON d.order_id=o.id
        WHERE d.status IN ('scheduled', 'exception')
          AND d.delivery_date >= :today
          AND o.status!='cancelled'
          AND o.pay_status!='refunded'
        GROUP BY d.delivery_date
        ORDER BY d.delivery_date ASC
        LIMIT 6
    """), {"today": today})).mappings().all()

    today_delivery = (await db.execute(text("""
        SELECT COUNT(*) AS total
        FROM delivery_days d JOIN orders o ON d.order_id=o.id
        WHERE d.delivery_date=:today
          AND d.status IN ('scheduled', 'delivered', 'exception')
          AND o.pay_status='paid'
          AND o.status NOT IN ('cancelled')
    """), {"today": today})).mappings().first()

    cycles = (await db.execute(text("""
        SELECT id, name, plan_code, start_date, capacity, ordered_count
        FROM cycles WHERE is_open=1 ORDER BY start_date
    """))).mappings().all()

    return {"ok": True, "data": {
        "totals": dict(totals) if totals else {},
        "periodSummary": period_summary,
        "upcoming": [dict(r) for r in upcoming],
        "todayDelivery": dict(today_delivery) if today_delivery else {"total": 0},
        "cycles": [dict(r) for r in cycles],
        "charts": {
            "orderStatus": [dict(r) for r in status_counts],
            "paymentStatus": [dict(r) for r in payment_counts],
            "deliveryStatus": [dict(r) for r in delivery_status],
            "deliveryTrend": [dict(r) for r in delivery_trend],
            "orderTrend": [dict(r) for r in order_trend],
            "cycleCapacity": [dict(r) for r in cycle_capacity],
        },
    }}


# ============ 订单管理 ============
@router.get("/orders", dependencies=[Depends(get_current_admin)])
async def list_orders(
    status: Optional[str] = None,
    plan: Optional[str] = None,
    pay_status: Optional[str] = None,
    pay_method: Optional[str] = None,
    search: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    q = select(Order)
    if status:
        q = q.where(Order.status == status)
    if plan:
        q = q.where(Order.plan_code == plan)
    if pay_status:
        q = q.where(Order.pay_status == pay_status)
    if not status and not pay_status and not search:
        q = q.where(Order.status != "cancelled", Order.pay_status != "refunded")
    if pay_method:
        q = q.where(Order.pay_method == pay_method)
    if search:
        like = f"%{search}%"
        q = q.where(
            Order.order_no.like(like) | Order.customer_name.like(like) |
            Order.phone.like(like) | Order.suburb.like(like)
        )
    if date_from:
        try:
            dt = datetime.strptime(date_from, "%Y-%m-%d")
            q = q.where(Order.created_at >= dt)
        except ValueError:
            pass
    if date_to:
        try:
            dt = datetime.strptime(date_to, "%Y-%m-%d") + timedelta(days=1) - timedelta(seconds=1)
            q = q.where(Order.created_at <= dt)
        except ValueError:
            pass
    q = q.order_by(Order.created_at.desc()).limit(500)
    rows = (await db.execute(q)).scalars().all()
    order_dicts = [_row_dict(r) for r in rows]

    children_by_parent: dict[int, list] = {}
    for o in order_dicts:
        pid = o.get("parent_order_id")
        if pid:
            children_by_parent.setdefault(pid, []).append(o)

    for o in order_dicts:
        if o.get("plan_code") == "monthly" and not o.get("parent_order_id"):
            o["is_monthly_parent"] = True
            o["child_orders"] = children_by_parent.get(o["id"], [])
        else:
            o["is_monthly_parent"] = False
            o["child_orders"] = []
        if not o.get("parent_order_id"):
            progress = (await db.execute(text("""
                SELECT
                  SUM(CASE WHEN status='delivered' THEN 1 ELSE 0 END) AS delivered,
                  SUM(CASE WHEN status='paused' THEN 1 ELSE 0 END) AS paused,
                  SUM(CASE WHEN status='exception' THEN 1 ELSE 0 END) AS exceptions
                FROM delivery_days WHERE order_id=:oid
            """), {"oid": o["id"]})).mappings().first()
            target = 20 if o.get("plan_code") == "monthly" else 5
            delivered = int((progress or {}).get("delivered") or 0)
            o["progress"] = {
                "target": target,
                "delivered": delivered,
                "paused": int((progress or {}).get("paused") or 0),
                "exceptions": int((progress or {}).get("exceptions") or 0),
                "remaining": max(target - delivered, 0),
                "label": f"{delivered}/{target}",
            }

    return {"ok": True, "data": order_dicts}


@router.post("/orders/manual", dependencies=[Depends(get_current_admin)])
async def create_manual_order(body: dict, db: AsyncSession = Depends(get_db)):
    required = ("plan_code", "cycle_id", "customer_name", "phone", "suburb", "address")
    missing = [k for k in required if not str(body.get(k) or "").strip()]
    if missing:
        return {"ok": False, "msg": f"缺少必填项：{', '.join(missing)}"}

    plan = (await db.execute(select(Plan).where(Plan.code == body["plan_code"]))).scalar_one_or_none()
    if not plan:
        return {"ok": False, "msg": "套餐不存在"}
    cycle = (await db.execute(select(Cycle).where(Cycle.id == int(body["cycle_id"])))).scalar_one_or_none()
    if not cycle:
        return {"ok": False, "msg": "预约周期不存在"}
    if cycle.plan_code != plan.code:
        return {"ok": False, "msg": "所选周期和套餐不匹配"}

    amount = Decimal(str(body.get("amount") or plan.price or 0))
    original_amount = Decimal(str(body.get("original_amount") or plan.price or amount))
    discount = Decimal(str(body.get("discount") or 0))
    pay_status = body.get("pay_status") or "paid"
    if pay_status not in ("paid", "cash_due", "pending"):
        return {"ok": False, "msg": "支付状态不正确"}
    pay_method = body.get("pay_method") or "transfer"
    status = "submitted"

    cycles_to_book = [cycle]
    if plan.code == "monthly":
        monthly_cycles = await _monthly_cycles_from_start(db, cycle)
        if not monthly_cycles:
            return {"ok": False, "msg": "该起始周后续配送周期不足 4 周，请选择其他起始日期"}
        cycles_to_book = monthly_cycles

    used_order_nos: set[str] = set()
    order_no = await _new_order_no(db, used_order_nos)
    common = {
        "plan_code": plan.code,
        "plan_name": plan.name,
        "amount": amount,
        "original_amount": original_amount,
        "discount": discount,
        "customer_name": body["customer_name"].strip(),
        "phone": body["phone"].strip(),
        "wechat": (body.get("wechat") or "").strip(),
        "suburb": body["suburb"].strip(),
        "address": body["address"].strip(),
        "delivery_note": body.get("delivery_note") or "",
        "placement_image": body.get("placement_image") or "",
        "email": body.get("email") or "",
        "unit_number": body.get("unit_number") or "",
        "street_address": body.get("street_address") or "",
        "postcode": body.get("postcode") or "",
        "state": body.get("state") or "NSW",
        "country": body.get("country") or "Australia",
        "drink_choice": body.get("drink_choice") or "water",
        "pay_method": pay_method,
        "pay_status": pay_status,
        "status": status,
        "source": "admin_manual",
        "internal_note": body.get("internal_note") or "后台手动加单",
    }

    parent_order = Order(
        **common,
        order_no=order_no,
        cycle_id=cycles_to_book[0].id,
        cycle_name=cycles_to_book[0].name,
        cycle_start=cycles_to_book[0].start_date,
        cycle_end=cycles_to_book[0].end_date,
    )
    db.add(parent_order)
    await db.flush()

    for child_cycle in cycles_to_book[1:]:
        db.add(Order(
            **{**common, "amount": Decimal(0), "original_amount": Decimal(0), "discount": Decimal(0)},
            order_no=await _new_order_no(db, used_order_nos),
            cycle_id=child_cycle.id,
            cycle_name=child_cycle.name,
            cycle_start=child_cycle.start_date,
            cycle_end=child_cycle.end_date,
            parent_order_id=parent_order.id,
        ))

    for c in cycles_to_book:
        await db.execute(update(Cycle).where(Cycle.id == c.id).values(ordered_count=Cycle.ordered_count + 1))

    if pay_status == "paid":
        await activate_order(parent_order, db, actor_type="admin", actor="manual_order")

    user = (await db.execute(select(User).where(User.phone == parent_order.phone))).scalar_one_or_none()
    if user:
        await db.execute(update(User).where(User.id == user.id).values(
            name=parent_order.customer_name,
            wechat=parent_order.wechat or user.wechat,
            suburb=parent_order.suburb,
            address=parent_order.address,
            default_note=parent_order.delivery_note or user.default_note,
            default_placement_image=parent_order.placement_image or user.default_placement_image,
            total_orders=User.total_orders + 1,
            total_spent=User.total_spent + amount,
        ))
    else:
        user = User(
            phone=parent_order.phone,
            name=parent_order.customer_name,
            wechat=parent_order.wechat,
            suburb=parent_order.suburb,
            address=parent_order.address,
            default_note=parent_order.delivery_note,
            default_placement_image=parent_order.placement_image,
            total_orders=1,
            total_spent=amount,
            email=parent_order.email,
        )
        db.add(user)
        await db.flush()

    if body.get("save_address") and user:
        existing = (await db.execute(
            select(UserAddress.id).where(
                UserAddress.user_id == user.id,
                UserAddress.address == parent_order.address,
                UserAddress.suburb == parent_order.suburb,
            )
        )).scalar_one_or_none()
        if not existing:
            count = (await db.execute(
                select(func.count()).select_from(UserAddress).where(UserAddress.user_id == user.id)
            )).scalar() or 0
            db.add(UserAddress(
                user_id=user.id,
                label=body.get("address_label") or "后台加单地址",
                contact_name=parent_order.customer_name,
                contact_phone=parent_order.phone,
                contact_wechat=parent_order.wechat,
                suburb=parent_order.suburb,
                address=parent_order.address,
                unit_number=parent_order.unit_number,
                street_address=parent_order.street_address,
                postcode=parent_order.postcode,
                state=parent_order.state,
                country=parent_order.country,
                delivery_note=parent_order.delivery_note,
                placement_image=parent_order.placement_image,
                is_default=count == 0,
            ))

    await db.commit()
    await db.refresh(parent_order)
    return {"ok": True, "data": {"order_no": parent_order.order_no, "id": parent_order.id, "status": parent_order.status}}


@router.patch("/orders/{order_id}", dependencies=[Depends(get_current_admin)])
async def update_order(order_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    fields = ["status", "pay_status", "internal_note", "delivery_note",
              "customer_name", "phone", "wechat", "suburb", "address",
              "unit_number", "street_address", "postcode", "state", "country",
              "placement_image", "drink_choice"]
    updates = {f: body[f] for f in fields if f in body}
    if not updates:
        return {"ok": False, "msg": "无更新字段"}
    before_order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not before_order:
        return {"ok": False, "msg": "订单不存在"}

    # Admin "生效中" is the operational confirmation: money is accepted and
    # the order should immediately expand into delivery days.
    if updates.get("status") == "active":
        updates["pay_status"] = "paid"

    if updates.get("status") == "completed":
        progress = await sync_order_progress(before_order, db)
        if progress["delivered"] < progress["target"]:
            return {
                "ok": False,
                "msg": f"不能直接完成整单，请按配送日逐天完成。当前进度 {progress['label']}",
            }

    await db.execute(update(Order).where(Order.id == order_id).values(**updates))
    await db.flush()

    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if order:
        if updates.get("status") == "active":
            await activate_order(order, db, actor_type="admin", actor="admin")
        elif updates.get("pay_status") == "paid":
            await activate_if_paid(order, db, actor_type="admin", actor="admin")
        if updates.get("status") == "cancelled":
            await db.execute(update(DeliveryDay).where(DeliveryDay.order_id == order.id).values(status="cancelled"))
        if any(k in updates for k in (
            "customer_name", "phone", "suburb", "address", "unit_number",
            "street_address", "postcode", "state", "country", "delivery_note",
            "placement_image", "drink_choice",
        )):
            day_updates = {k: updates[k] for k in (
                "customer_name", "phone", "suburb", "address", "unit_number",
                "street_address", "postcode", "state", "country", "delivery_note",
                "placement_image", "drink_choice",
            ) if k in updates}
            if day_updates:
                await db.execute(
                    update(DeliveryDay).where(
                        DeliveryDay.order_id == order.id,
                        DeliveryDay.status == "scheduled",
                    ).values(**day_updates)
                )

    await db.commit()

    if "status" in updates:
        if order:
            new_status = updates["status"]

            async def _notify():
                async with async_session() as s:
                    await notify_order_status_changed(order, new_status, s)

            asyncio.create_task(_notify())

    return {"ok": True}


@router.post("/orders/{order_id}/complete-next-day", dependencies=[Depends(get_current_admin)])
async def complete_next_delivery_day(order_id: int, db: AsyncSession = Depends(get_db)):
    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.status == "cancelled" or order.pay_status == "refunded":
        return {"ok": False, "msg": "已取消或已退款订单不能推进配送"}
    if order.pay_status != "paid":
        return {"ok": False, "msg": "请先确认收款并生效，再推进配送日"}
    if order.status == "completed":
        progress = await sync_order_progress(order, db)
        return {"ok": False, "msg": f"订单已完成，当前进度 {progress['label']}"}

    if order.status != "active":
        await activate_order(order, db, actor_type="admin", actor="complete_next_day")
    else:
        await ensure_delivery_schedule(order, db)

    delivery_day = (await db.execute(
        select(DeliveryDay)
        .where(
            DeliveryDay.order_id == order.id,
            DeliveryDay.status.in_(["scheduled", "exception"]),
        )
        .order_by(DeliveryDay.delivery_date)
    )).scalars().first()
    if not delivery_day:
        progress = await sync_order_progress(order, db)
        await db.commit()
        return {"ok": False, "msg": f"没有待完成配送日，当前进度 {progress['label']}", "data": {"progress": progress}}

    await mark_delivery_day_status(delivery_day, db, "delivered")
    progress = await sync_order_progress(order, db)
    day_payload = {
        "id": delivery_day.id,
        "delivery_date": delivery_day.delivery_date,
        "status": delivery_day.status,
    }
    await db.commit()
    return {"ok": True, "data": {"delivery_day": day_payload, "progress": progress}}


@router.post("/orders/{order_id}/undo-last-delivery-day", dependencies=[Depends(get_current_admin)])
async def undo_last_delivery_day(order_id: int, db: AsyncSession = Depends(get_db)):
    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.status == "cancelled" or order.pay_status == "refunded":
        return {"ok": False, "msg": "已取消或已退款订单不能撤回配送进度"}

    delivery_day = (await db.execute(
        select(DeliveryDay)
        .where(DeliveryDay.order_id == order.id, DeliveryDay.status == "delivered")
        .order_by(DeliveryDay.completed_at.desc(), DeliveryDay.delivery_date.desc())
    )).scalars().first()
    if not delivery_day:
        progress = await sync_order_progress(order, db)
        return {"ok": False, "msg": f"没有可撤回的已完成配送日，当前进度 {progress['label']}"}

    await mark_delivery_day_status(delivery_day, db, "scheduled")
    progress = await sync_order_progress(order, db)
    day_payload = {
        "id": delivery_day.id,
        "delivery_date": delivery_day.delivery_date,
        "status": delivery_day.status,
    }
    await db.commit()
    return {"ok": True, "data": {"delivery_day": day_payload, "progress": progress}}


@router.delete("/orders/{order_id}", dependencies=[Depends(get_current_admin)])
async def cancel_order(order_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(update(Order).where(Order.id == order_id).values(status="cancelled"))
    await db.execute(update(DeliveryDay).where(DeliveryDay.order_id == order_id).values(status="cancelled"))
    await db.commit()
    return {"ok": True}


@router.post("/orders/{order_id}/refund", dependencies=[Depends(get_current_admin)])
async def refund_order(order_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    parent_id = order.parent_order_id or order.id
    rows = (await db.execute(
        select(Order).where((Order.id == parent_id) | (Order.parent_order_id == parent_id))
    )).scalars().all()
    ids = [r.id for r in rows]
    if not ids:
        return {"ok": False, "msg": "订单不存在"}
    reason = (body.get("reason") or "后台退款").strip()
    parent_row = next((r for r in rows if r.id == parent_id), rows[0])
    raw_amount = body.get("amount")
    if raw_amount in (None, ""):
        refund_amount = Decimal(str(parent_row.amount or 0))
    else:
        try:
            refund_amount = Decimal(str(raw_amount))
        except Exception:
            return {"ok": False, "msg": "退款金额格式不正确"}
    if refund_amount < 0:
        return {"ok": False, "msg": "退款金额不能小于 0"}
    refund_time = datetime.now()
    stamp = refund_time.strftime("%Y-%m-%d %H:%M")
    for row in rows:
        note = (row.internal_note or "").strip()
        row_refund_amount = refund_amount if row.id == parent_id else Decimal(0)
        refund_note = f"[{stamp}] 已退款 ${row_refund_amount}：{reason}"
        row.internal_note = f"{note}\n{refund_note}".strip() if note else refund_note
        row.refund_amount = row_refund_amount
        row.refund_reason = reason
        row.refunded_at = refund_time
        row.updated_at = refund_time
        row.status = "cancelled"
        row.pay_status = "refunded"
    if ids:
        await db.execute(update(DeliveryDay).where(DeliveryDay.order_id.in_(ids)).values(status="cancelled"))
    await db.commit()
    return {"ok": True, "data": {
        "affected": len(ids),
        "refund_amount": float(refund_amount),
        "refund_reason": reason,
        "refunded_at": refund_time.isoformat(),
    }}


# ============ 套餐管理 ============
@router.get("/plans", dependencies=[Depends(get_current_admin)])
async def list_plans(db: AsyncSession = Depends(get_db)):
    plans = (await db.execute(select(Plan).order_by(Plan.sort_order))).scalars().all()
    features = (await db.execute(select(PlanFeature).order_by(PlanFeature.sort_order))).scalars().all()
    data = []
    for p in plans:
        d = _row_dict(p)
        d["features"] = [_row_dict(f) for f in features if f.plan_id == p.id]
        data.append(d)
    return {"ok": True, "data": data}


@router.patch("/plans/{plan_id}", dependencies=[Depends(get_current_admin)])
async def update_plan(plan_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    fields = ["name", "subtitle", "price", "original_price", "per_meal_price",
              "weeks", "days_per_week", "dishes_per_day", "rice_per_day",
              "description", "accent_color", "is_active", "sort_order"]
    updates = {f: body[f] for f in fields if f in body}
    if not updates:
        return {"ok": False}
    await db.execute(update(Plan).where(Plan.id == plan_id).values(**updates))
    await db.commit()
    return {"ok": True}


@router.post("/plan-features", dependencies=[Depends(get_current_admin)])
async def add_plan_feature(body: dict, db: AsyncSession = Depends(get_db)):
    db.add(PlanFeature(
        plan_id=body["plan_id"], icon=body.get("icon", "fa-check"),
        content=body["content"], sort_order=body.get("sort_order", 0), is_active=1,
    ))
    await db.commit()
    return {"ok": True}


@router.patch("/plan-features/{fid}", dependencies=[Depends(get_current_admin)])
async def update_plan_feature(fid: int, body: dict, db: AsyncSession = Depends(get_db)):
    updates = {}
    for k in ("icon", "content", "sort_order", "is_active"):
        if k in body:
            updates[k] = body[k]
    if updates:
        await db.execute(update(PlanFeature).where(PlanFeature.id == fid).values(**updates))
        await db.commit()
    return {"ok": True}


@router.delete("/plan-features/{fid}", dependencies=[Depends(get_current_admin)])
async def delete_plan_feature(fid: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(PlanFeature).where(PlanFeature.id == fid))
    await db.commit()
    return {"ok": True}


# ============ 预约周期 ============
@router.get("/cycles", dependencies=[Depends(get_current_admin)])
async def list_cycles(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Cycle).order_by(Cycle.start_date.desc()))).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.post("/cycles", dependencies=[Depends(get_current_admin)])
async def create_cycle(body: dict, db: AsyncSession = Depends(get_db)):
    db.add(Cycle(
        name=body["name"], plan_code=body["plan_code"],
        start_date=body["start_date"], end_date=body["end_date"],
        capacity=body.get("capacity", 50), is_open=body.get("is_open", 1),
    ))
    await db.commit()
    return {"ok": True}


@router.patch("/cycles/{cid}", dependencies=[Depends(get_current_admin)])
async def update_cycle(cid: int, body: dict, db: AsyncSession = Depends(get_db)):
    fields = ["name", "plan_code", "start_date", "end_date", "capacity", "is_open"]
    updates = {f: body[f] for f in fields if f in body}
    if not updates:
        return {"ok": False}
    await db.execute(update(Cycle).where(Cycle.id == cid).values(**updates))
    await db.commit()
    return {"ok": True}


@router.delete("/cycles/{cid}", dependencies=[Depends(get_current_admin)])
async def delete_cycle(cid: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(Cycle).where(Cycle.id == cid))
    await db.commit()
    return {"ok": True}


# ============ 菜单 ============
def _dish_detail(d: Dish) -> dict:
    return {
        "id": d.id, "name": d.name, "category": d.category,
        "spice_level": d.spice_level, "flavor_tags": d.flavor_tags,
        "description": d.description or "", "status": d.status,
    }


@router.get("/menus", dependencies=[Depends(get_current_admin)])
async def admin_list_menus(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Menu).order_by(Menu.week_start.desc(), Menu.day_index))).scalars().all()
    ids = set()
    for r in rows:
        if r.dish1_id:
            ids.add(r.dish1_id)
        if r.dish2_id:
            ids.add(r.dish2_id)
    dish_map = {}
    if ids:
        dr = (await db.execute(select(Dish).where(Dish.id.in_(ids)))).scalars().all()
        dish_map = {d.id: d for d in dr}
    data = []
    for r in rows:
        d = _row_dict(r)
        if r.dish1_id and r.dish1_id in dish_map:
            d["dish1_detail"] = _dish_detail(dish_map[r.dish1_id])
        if r.dish2_id and r.dish2_id in dish_map:
            d["dish2_detail"] = _dish_detail(dish_map[r.dish2_id])
        data.append(d)
    return {"ok": True, "data": data}


@router.post("/menus", dependencies=[Depends(get_current_admin)])
async def upsert_menu(body: dict, db: AsyncSession = Depends(get_db)):
    existing = (await db.execute(
        select(Menu).where(Menu.week_start == body["week_start"], Menu.day_index == body["day_index"])
    )).scalar_one_or_none()
    values = {
        "dish1": body["dish1"], "dish2": body["dish2"],
        "staple": body.get("staple", "米饭 ×2"), "drink": body.get("drink", "水 / 饮品 / 汤"),
        "side": body.get("side"), "note": body.get("note"),
        "is_published": body.get("is_published", 1),
    }
    if "dish1_id" in body:
        values["dish1_id"] = body["dish1_id"]
    if "dish2_id" in body:
        values["dish2_id"] = body["dish2_id"]
    if existing:
        await db.execute(update(Menu).where(Menu.id == existing.id).values(**values))
        menu_id = existing.id
    else:
        menu = Menu(
            week_start=body["week_start"], day_index=body["day_index"],
            dish1=body["dish1"], dish2=body["dish2"],
            dish1_id=body.get("dish1_id"),
            dish2_id=body.get("dish2_id"),
            staple=body.get("staple", "米饭 ×2"), drink=body.get("drink", "水 / 饮品 / 汤"),
            side=body.get("side"), note=body.get("note"),
            is_published=body.get("is_published", 1),
        )
        db.add(menu)
        await db.flush()
        menu_id = menu.id
    await db.execute(
        update(DeliveryDay)
        .where(
            DeliveryDay.week_start == body["week_start"],
            DeliveryDay.day_index == body["day_index"],
        )
        .values(menu_id=menu_id)
    )
    await db.commit()
    return {"ok": True}


@router.delete("/menus/{mid}", dependencies=[Depends(get_current_admin)])
async def delete_menu(mid: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(Menu).where(Menu.id == mid))
    await db.commit()
    return {"ok": True}


# ============ Dish Library ============
@router.get("/dishes", dependencies=[Depends(get_current_admin)])
async def list_dishes(category: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    q = select(Dish).where(Dish.status == "active")
    if category:
        q = q.where(Dish.category == category)
    q = q.order_by(Dish.category, Dish.name)
    rows = (await db.execute(q)).scalars().all()
    return {
        "ok": True,
        "data": [{
            "id": d.id,
            "name": d.name,
            "category": d.category,
            "spice_level": d.spice_level,
            "flavor_tags": d.flavor_tags,
            "description": d.description,
            "status": d.status,
        } for d in rows],
    }


@router.post("/dishes", dependencies=[Depends(get_current_admin)])
async def create_dish(body: dict, db: AsyncSession = Depends(get_db)):
    d = Dish(
        name=body["name"],
        category=body["category"],
        spice_level=body.get("spice_level", 0),
        flavor_tags=json.dumps(body.get("flavor_tags", []), ensure_ascii=False),
        description=body.get("description", ""),
    )
    db.add(d)
    await db.commit()
    return {"ok": True}


@router.patch("/dishes/{dish_id}", dependencies=[Depends(get_current_admin)])
async def update_dish(dish_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    updates = {}
    for k in ("name", "category", "spice_level", "description", "status"):
        if k in body:
            updates[k] = body[k]
    if "flavor_tags" in body:
        updates["flavor_tags"] = json.dumps(body["flavor_tags"], ensure_ascii=False)
    if updates:
        await db.execute(update(Dish).where(Dish.id == dish_id).values(**updates))
        await db.commit()
    return {"ok": True}


@router.delete("/dishes/{dish_id}", dependencies=[Depends(get_current_admin)])
async def delete_dish(dish_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(update(Dish).where(Dish.id == dish_id).values(status="archived"))
    await db.commit()
    return {"ok": True}


@router.delete("/dishes/batch/{category}", dependencies=[Depends(get_current_admin)])
async def batch_delete_dishes(category: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        update(Dish).where(Dish.category == category).values(status="archived")
    )
    await db.commit()
    return {"ok": True, "data": {"deleted": result.rowcount}}


@router.post("/dishes/import", dependencies=[Depends(get_current_admin)])
async def import_dishes(body: dict, db: AsyncSession = Depends(get_db)):
    items = body.get("dishes", [])
    if not isinstance(items, list):
        return {"ok": False, "msg": "dishes 应为数组"}
    created = 0
    errors = []
    for i, item in enumerate(items):
        name = (item.get("name") or "").strip()
        if not name:
            errors.append(f"第{i+1}行缺少 name")
            continue
        cat = item.get("category", "other")
        spice = int(item.get("spice_level", 0))
        tags = item.get("flavor_tags", "")
        if isinstance(tags, list):
            import json
            tags = json.dumps(tags, ensure_ascii=False)
        desc = item.get("description", "")
        db.add(Dish(name=name, category=cat, spice_level=spice, flavor_tags=tags, description=desc))
        created += 1
    await db.commit()
    return {"ok": True, "data": {"created": created, "errors": errors}}


# ============ 兑换码 ============
@router.get("/redeem-codes", dependencies=[Depends(get_current_admin)])
async def list_redeem_codes(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(RedeemCode).order_by(RedeemCode.id.desc()))).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.get("/redeem-codes/export", dependencies=[Depends(get_current_admin)])
async def export_redeem_codes(db: AsyncSession = Depends(get_db)):
    import csv
    import io

    from fastapi.responses import StreamingResponse

    rows = (await db.execute(select(RedeemCode).order_by(RedeemCode.id.desc()))).scalars().all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id", "code", "type", "amount", "applies_to", "max_use", "used_count",
        "bound_phone", "bound_customer", "bound_order_no", "used_at", "batch_prefix",
        "expires_at", "note", "remark", "is_active", "created_at",
    ])
    for r in rows:
        writer.writerow([
            r.id, r.code, r.type, r.amount, r.applies_to, r.max_use, r.used_count,
            r.bound_phone or "", getattr(r, "bound_customer", "") or "",
            getattr(r, "bound_order_no", "") or "",
            str(getattr(r, "used_at", "") or ""),
            getattr(r, "batch_prefix", "") or "",
            str(r.expires_at or ""), r.note or "", getattr(r, "remark", "") or "",
            r.is_active, str(r.created_at or ""),
        ])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=redeem_codes.csv"},
    )


@router.post("/redeem-codes", dependencies=[Depends(get_current_admin)])
async def create_redeem_code(body: dict, db: AsyncSession = Depends(get_db)):
    validation_error = await _validate_redeem_payload(body, db)
    if validation_error:
        return {"ok": False, "msg": validation_error}
    prefix = body.get("prefix") or body.get("batch_prefix") or ""
    code = (body.get("code") or _gen_code(prefix)).upper()
    remark = _redeem_remark(body)
    amount = _redeem_amount(body) if body.get("type") == "discount" else Decimal(0)
    try:
        db.add(RedeemCode(
            code=code, type=body["type"], amount=amount,
            applies_to=body.get("applies_to", "all"), max_use=body.get("max_use", 1),
            bound_phone=body.get("bound_phone"),
            bound_customer=body.get("bound_customer"),
            bound_order_no=body.get("bound_order_no"),
            batch_prefix=prefix or None,
            expires_at=_parse_expires_at(body.get("expires_at")),
            note=remark,
            remark=remark,
        ))
        await db.commit()
        return {"ok": True, "data": {"code": code}}
    except Exception:
        await db.rollback()
        return {"ok": False, "msg": "兑换码已存在"}


@router.post("/redeem-codes/batch", dependencies=[Depends(get_current_admin)])
async def batch_create_redeem(body: dict, db: AsyncSession = Depends(get_db)):
    validation_error = await _validate_redeem_payload(body, db)
    if validation_error:
        return {"ok": False, "msg": validation_error}
    count = min(int(body.get("count", 10)), 500)
    prefix = body.get("prefix") or body.get("batch_prefix") or ""
    remark = _redeem_remark(body)
    expires_at = _parse_expires_at(body.get("expires_at"))
    amount = _redeem_amount(body) if body.get("type") == "discount" else Decimal(0)
    codes = []
    attempts = 0
    while len(codes) < count and attempts < count * 5:
        attempts += 1
        code = _gen_code(prefix)
        existing = (await db.execute(
            select(RedeemCode).where(RedeemCode.code == code)
        )).scalar_one_or_none()
        if existing:
            continue
        db.add(RedeemCode(
            code=code, type=body["type"], amount=amount,
            applies_to=body.get("applies_to", "all"), max_use=body.get("max_use", 1),
            batch_prefix=prefix or None,
            expires_at=expires_at,
            note=remark,
            remark=remark,
        ))
        await db.flush()
        codes.append(code)
    await db.commit()
    return {"ok": True, "data": codes}


@router.patch("/redeem-codes/{rid}/revoke", dependencies=[Depends(get_current_admin)])
async def revoke_redeem_code(rid: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        update(RedeemCode).where(RedeemCode.id == rid).values(is_active=0)
    )
    await db.commit()
    if result.rowcount == 0:
        return {"ok": False, "msg": "兑换码不存在"}
    return {"ok": True}


@router.patch("/redeem-codes/{rid}", dependencies=[Depends(get_current_admin)])
async def update_redeem_code(rid: int, body: dict, db: AsyncSession = Depends(get_db)):
    updates = {}
    if "is_active" in body:
        updates["is_active"] = body["is_active"]
    remark = _redeem_remark(body)
    if remark is not None:
        updates["note"] = remark
        updates["remark"] = remark
    if updates:
        await db.execute(update(RedeemCode).where(RedeemCode.id == rid).values(**updates))
        await db.commit()
    return {"ok": True}


# ============ 本周配送看板 ============
@router.get("/week-board", dependencies=[Depends(get_current_admin)])
async def week_board(week_start: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    if week_start:
        monday = week_start_for(parse_ymd(week_start))
    else:
        monday = week_start_for(date_cls.today())
    friday = monday + timedelta(days=4)
    dates = [monday + timedelta(days=i) for i in range(5)]
    date_keys = [format_ymd(d) for d in dates]

    rows = (await db.execute(
        select(DeliveryDay, Order)
        .join(Order, DeliveryDay.order_id == Order.id)
        .where(
            DeliveryDay.delivery_date >= date_keys[0],
            DeliveryDay.delivery_date <= date_keys[-1],
            Order.status != "cancelled",
        )
        .order_by(DeliveryDay.delivery_date, DeliveryDay.suburb, DeliveryDay.customer_name)
    )).all()

    by_order: dict[int, dict] = {}
    order_cache: dict[int, Order] = {}
    for delivery_day, order in rows:
        order_cache[order.id] = order
        item = by_order.setdefault(order.id, {
            "order_id": order.id,
            "order_no": order.order_no,
            "customer_name": order.customer_name,
            "phone": order.phone,
            "plan_name": order.plan_name,
            "plan_code": order.plan_code,
            "pay_status": order.pay_status,
            "order_status": order.status,
            "suburb": order.suburb,
            "progress": "",
            "target_days": delivery_target_days(order),
            "remaining": delivery_target_days(order),
            "days": {},
            "exception": "",
        })
        day = schedule_row_dict(delivery_day)
        item["days"][delivery_day.delivery_date] = day
        if delivery_day.status == "exception":
            item["exception"] = delivery_day.exception_reason or "配送日异常"

    pending_orders = (await db.execute(
        select(Order).where(
            Order.status.not_in(["cancelled", "completed", "active"]),
            Order.cycle_start <= format_ymd(friday),
            Order.cycle_end >= format_ymd(monday),
        ).order_by(Order.created_at.desc()).limit(200)
    )).scalars().all()
    for order in pending_orders:
        if order.id in by_order:
            continue
        by_order[order.id] = {
            "order_id": order.id,
            "order_no": order.order_no,
            "customer_name": order.customer_name,
            "phone": order.phone,
            "plan_name": order.plan_name,
            "plan_code": order.plan_code,
            "pay_status": order.pay_status,
            "order_status": order.status,
            "suburb": order.suburb,
            "progress": "0/" + str(delivery_target_days(order)),
            "target_days": delivery_target_days(order),
            "remaining": delivery_target_days(order),
            "days": {},
            "exception": "未收款" if order.pay_status != "paid" else "待确认",
        }
        order_cache[order.id] = order

    for oid, item in by_order.items():
        progress = await sync_order_progress(order_cache[oid], db)
        item["progress"] = progress["label"]
        item["remaining"] = progress["remaining"]
        if progress["exceptions"] and not item["exception"]:
            item["exception"] = f"{progress['exceptions']} 个异常日"
    await db.commit()

    return {"ok": True, "data": {
        "week_start": format_ymd(monday),
        "week_end": format_ymd(friday),
        "dates": [
            {"date": format_ymd(d), "label": ["周一", "周二", "周三", "周四", "周五"][i]}
            for i, d in enumerate(dates)
        ],
        "rows": list(by_order.values()),
    }}


@router.patch("/delivery-days/route-assign", dependencies=[Depends(get_current_admin)])
async def delivery_day_route_assign(body: dict, db: AsyncSession = Depends(get_db)):
    day_ids = body.get("order_ids", []) or body.get("delivery_day_ids", [])
    route_group = body.get("route_group")
    stop_orders = body.get("stop_orders", {})
    for did in day_ids:
        updates = {}
        if route_group is not None:
            updates["route_group"] = route_group
        if str(did) in stop_orders:
            updates["stop_order"] = stop_orders[str(did)]
        if "driver_id" in body:
            updates["assigned_driver_id"] = body["driver_id"]
        if updates:
            await db.execute(update(DeliveryDay).where(DeliveryDay.id == did).values(**updates))
    await db.commit()
    return {"ok": True}


@router.patch("/delivery-days/{day_id}", dependencies=[Depends(get_current_admin)])
async def update_delivery_day(day_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    delivery_day = (await db.execute(select(DeliveryDay).where(DeliveryDay.id == day_id))).scalar_one_or_none()
    if not delivery_day:
        return {"ok": False, "msg": "配送日不存在"}
    status = body.get("status")
    if status:
        if status not in ("scheduled", "delivered", "paused", "cancelled", "exception"):
            return {"ok": False, "msg": "配送日状态无效"}
        await mark_delivery_day_status(
            delivery_day,
            db,
            status,
            exception_reason=body.get("exception_reason"),
        )
    address_fields = [
        "customer_name", "phone", "suburb", "address", "unit_number", "street_address",
        "postcode", "state", "country", "delivery_note", "placement_image", "drink_choice",
        "route_group", "stop_order", "assigned_driver_id",
    ]
    updates = {f: body[f] for f in address_fields if f in body}
    if updates:
        await db.execute(update(DeliveryDay).where(DeliveryDay.id == day_id).values(**updates))
    await db.commit()
    return {"ok": True}


@router.post("/batch/preview", dependencies=[Depends(get_current_admin)])
async def batch_preview(body: dict, db: AsyncSession = Depends(get_db)):
    action = body.get("action")
    order_ids = body.get("order_ids", [])
    if action not in ("mark_paid", "activate", "exception", "cancel", "pause"):
        return {"ok": False, "msg": "不支持的批量操作"}
    if not order_ids:
        return {"ok": False, "msg": "请选择订单"}
    orders = (await db.execute(select(Order).where(Order.id.in_(order_ids)))).scalars().all()
    preview = []
    for order in orders:
        target_status = order.status
        target_pay_status = order.pay_status
        note = ""
        if action == "mark_paid":
            target_pay_status = "paid"
            target_status = "active" if order.status not in ("cancelled", "completed") else order.status
        elif action == "activate":
            if order.pay_status != "paid":
                note = "未收款，不能生效"
            else:
                target_status = "active"
        elif action == "exception":
            target_status = "exception"
        elif action == "cancel":
            target_status = "cancelled"
        elif action == "pause":
            note = f"{body.get('pause_from', '')} ~ {body.get('pause_to', '')}"
        preview.append({
            "id": order.id,
            "order_no": order.order_no,
            "customer_name": order.customer_name,
            "from_status": order.status,
            "to_status": target_status,
            "from_pay_status": order.pay_status,
            "to_pay_status": target_pay_status,
            "note": note,
        })
    return {"ok": True, "data": {"action": action, "count": len(preview), "items": preview}}


@router.post("/batch/execute", dependencies=[Depends(get_current_admin)])
async def batch_execute(body: dict, db: AsyncSession = Depends(get_db)):
    action = body.get("action")
    order_ids = body.get("order_ids", [])
    if action not in ("mark_paid", "activate", "exception", "cancel", "pause"):
        return {"ok": False, "msg": "不支持的批量操作"}
    if not order_ids:
        return {"ok": False, "msg": "请选择订单"}
    orders = (await db.execute(select(Order).where(Order.id.in_(order_ids)))).scalars().all()
    if not orders:
        return {"ok": False, "msg": "订单不存在"}

    batch_id = uuid.uuid4().hex
    before = await snapshot_orders_and_days(db, [o.id for o in orders])
    affected = []
    errors = []

    for order in orders:
        if action == "mark_paid":
            order.pay_status = "paid"
            await activate_order(order, db, actor_type="admin", actor="admin", batch_id=batch_id)
            affected.append(order.id)
        elif action == "activate":
            if order.pay_status != "paid":
                errors.append({"order_no": order.order_no, "msg": "未收款"})
                continue
            await activate_order(order, db, actor_type="admin", actor="admin", batch_id=batch_id)
            affected.append(order.id)
        elif action == "exception":
            await db.execute(update(Order).where(Order.id == order.id).values(status="exception"))
            order.status = "exception"
            affected.append(order.id)
        elif action == "cancel":
            await db.execute(update(Order).where(Order.id == order.id).values(status="cancelled"))
            await db.execute(update(DeliveryDay).where(DeliveryDay.order_id == order.id).values(status="cancelled"))
            affected.append(order.id)
        elif action == "pause":
            pause_from = body.get("pause_from")
            pause_to = body.get("pause_to")
            if not pause_from or not pause_to:
                return {"ok": False, "msg": "请选择暂停日期"}
            await apply_pause(order, db, pause_from, pause_to, reason=body.get("reason"), batch_id=batch_id)
            affected.append(order.id)

    await db.flush()
    after = await snapshot_orders_and_days(db, [o.id for o in orders])
    await create_batch_operation(
        db,
        action=action,
        before=before,
        after=after,
        batch_id=batch_id,
        actor="admin",
        description=body.get("description"),
    )
    await db.commit()
    return {"ok": True, "data": {"batch_id": batch_id, "affected": len(affected), "errors": errors}}


@router.post("/batch/{batch_id}/undo", dependencies=[Depends(get_current_admin)])
async def batch_undo(batch_id: str, db: AsyncSession = Depends(get_db)):
    batch = (await db.execute(select(BatchOperation).where(BatchOperation.batch_id == batch_id))).scalar_one_or_none()
    if not batch:
        return {"ok": False, "msg": "批量操作不存在"}
    if batch.status == "reverted":
        return {"ok": False, "msg": "该批量操作已撤回"}
    await restore_batch_operation(batch, db)
    await db.commit()
    return {"ok": True}


# ============ 备餐统计 ============
@router.get("/prep-summary", dependencies=[Depends(get_current_admin)])
async def prep_summary(date: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")

    selected_date = parse_ymd(date)
    week_start_date = week_start_for(selected_date)
    week_start = format_ymd(week_start_date)
    week_end = format_ymd(week_start_date + timedelta(days=4))
    day_index = selected_date.weekday()

    week_rows = (await db.execute(
        select(DeliveryDay, Order)
        .join(Order, DeliveryDay.order_id == Order.id)
        .where(
            DeliveryDay.delivery_date >= week_start,
            DeliveryDay.delivery_date <= week_end,
            DeliveryDay.status.in_(["scheduled", "delivered"]),
            Order.status.in_(["active", "delivering", "completed"]),
            Order.pay_status == "paid",
        )
        .order_by(DeliveryDay.delivery_date, DeliveryDay.suburb, DeliveryDay.customer_name)
    )).all()

    rows_by_date: dict[str, list[tuple[DeliveryDay, Order]]] = {}
    for delivery_day, order in week_rows:
        rows_by_date.setdefault(delivery_day.delivery_date, []).append((delivery_day, order))

    rows = rows_by_date.get(date, [])
    total_count = len(rows)
    by_plan: dict[str, int] = {}
    notes = []
    for delivery_day, order in rows:
        plan_key = order.plan_name or order.plan_code
        by_plan[plan_key] = by_plan.get(plan_key, 0) + 1
        if delivery_day.delivery_note:
            notes.append({
                "customer_name": delivery_day.customer_name,
                "phone": delivery_day.phone,
                "note": delivery_day.delivery_note,
                "suburb": delivery_day.suburb,
            })

    menus = (await db.execute(
        select(Menu).where(Menu.week_start == week_start, Menu.day_index == day_index)
    )).scalars().all()
    week_menus = (await db.execute(
        select(Menu).where(Menu.week_start == week_start)
    )).scalars().all()
    menu_by_day = {m.day_index: m for m in week_menus}

    week_days = []
    for offset in range(5):
        d = week_start_date + timedelta(days=offset)
        date_key = format_ymd(d)
        day_rows = rows_by_date.get(date_key, [])
        count = len(day_rows)
        menu = menu_by_day.get(offset)
        week_days.append({
            "date": date_key,
            "day_index": offset,
            "dish1": menu.dish1 if menu else "未设置菜单",
            "dish2": menu.dish2 if menu else "未设置菜单",
            "staple": menu.staple if menu else "米饭 ×2",
            "drink": menu.drink if menu else "水 / 饮品 / 汤",
            "side": menu.side if menu else None,
            "persons": count,
            "delivery_count": count,
            "dish1_count": count,
            "dish2_count": count,
            "rice": count * 2,
            "drink_count": count,
            "notes_count": sum(1 for delivery_day, _order in day_rows if delivery_day.delivery_note),
        })

    daily = []
    for m in menus:
        daily.append({
            "date": date,
            "day_index": m.day_index,
            "dish1": m.dish1,
            "dish2": m.dish2,
            "staple": m.staple,
            "drink": m.drink,
            "side": m.side,
            "persons": total_count,
            "dish1_count": total_count,
            "dish2_count": total_count,
            "rice": total_count * 2,
            "drink_count": total_count,
        })
    daily = [{
        "date": date,
        "day_index": day_index,
        "dish1": "未设置菜单",
        "dish2": "未设置菜单",
        "staple": "米饭 ×2",
        "drink": "水 / 饮品 / 汤",
        "side": None,
        "persons": total_count,
        "dish1_count": total_count,
        "dish2_count": total_count,
        "rice": total_count * 2,
        "drink_count": total_count,
    }] if not daily else daily
    customers = []
    for delivery_day, order in rows:
        customers.append({
            "delivery_day_id": delivery_day.id,
            "order_id": order.id,
            "order_no": order.order_no,
            "customer_name": delivery_day.customer_name,
            "phone": delivery_day.phone,
            "plan_name": order.plan_name,
            "plan_code": order.plan_code,
            "suburb": delivery_day.suburb,
            "address": delivery_day.address,
            "delivery_note": delivery_day.delivery_note,
            "route_group": delivery_day.route_group,
            "stop_order": delivery_day.stop_order,
            "status": delivery_day.status,
        })
    return {"ok": True, "data": {
        "date": date,
        "weekStart": week_start,
        "weekEnd": week_end,
        "totalCount": total_count,
        "orders": [{"plan_name": k, "count": v} for k, v in by_plan.items()],
        "daily": daily,
        "weekDays": week_days,
        "customers": customers,
        "notes": notes,
    }}


# ============ 配送清单 ============
@router.get("/delivery", dependencies=[Depends(get_current_admin)])
async def delivery_list(date: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    rows = (await db.execute(
        select(DeliveryDay, Order, Menu)
        .join(Order, DeliveryDay.order_id == Order.id)
        .outerjoin(Menu, DeliveryDay.menu_id == Menu.id)
        .where(
            DeliveryDay.delivery_date == date,
            DeliveryDay.status.in_(["scheduled", "delivered"]),
            Order.status.in_(["active", "delivering"]),
            Order.pay_status == "paid",
        )
        .order_by(DeliveryDay.route_group, DeliveryDay.stop_order, DeliveryDay.suburb, DeliveryDay.customer_name)
    )).all()
    data = []
    for delivery_day, order, menu in rows:
        data.append({
            "id": delivery_day.id,
            "delivery_day_id": delivery_day.id,
            "order_id": order.id,
            "order_no": delivery_day.order_no,
            "customer_name": delivery_day.customer_name,
            "phone": delivery_day.phone,
            "wechat": order.wechat,
            "suburb": delivery_day.suburb,
            "address": delivery_day.address,
            "plan_name": order.plan_name,
            "delivery_note": delivery_day.delivery_note,
            "placement_image": delivery_day.placement_image,
            "status": delivery_day.status,
            "order_status": "active" if order.status == "delivering" else order.status,
            "delivery_date": delivery_day.delivery_date,
            "cycle_start": order.cycle_start,
            "cycle_end": order.cycle_end,
            "route_group": delivery_day.route_group,
            "stop_order": delivery_day.stop_order,
            "assigned_driver_id": delivery_day.assigned_driver_id,
            "unit_number": delivery_day.unit_number,
            "street_address": delivery_day.street_address,
            "postcode": delivery_day.postcode,
            "drink_choice": delivery_day.drink_choice,
            "dish1": menu.dish1 if menu else "",
            "dish2": menu.dish2 if menu else "",
        })
    return {"ok": True, "data": data}


# ============ Driver Management ============
@router.get("/drivers", dependencies=[Depends(get_current_admin)])
async def list_drivers(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Driver).order_by(Driver.id.desc()))).scalars().all()
    return {
        "ok": True,
        "data": [
            {"id": d.id, "name": d.name, "phone": d.phone, "status": d.status, "created_at": str(d.created_at)}
            for d in rows
        ],
    }


@router.post("/drivers", dependencies=[Depends(get_current_admin)])
async def create_driver(body: dict, db: AsyncSession = Depends(get_db)):
    name = body.get("name", "")
    phone = body.get("phone", "")
    password = body.get("password", "")
    if not name or not phone or not password:
        return {"ok": False, "msg": "请填写完整信息"}
    existing = (await db.execute(select(Driver).where(Driver.phone == phone))).scalar_one_or_none()
    if existing:
        return {"ok": False, "msg": "手机号已存在"}
    d = Driver(name=name, phone=phone, password_hash=hash_password(password))
    db.add(d)
    await db.commit()
    return {"ok": True}


@router.patch("/drivers/{driver_id}", dependencies=[Depends(get_current_admin)])
async def update_driver(driver_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    updates = {}
    for k in ("name", "status"):
        if k in body:
            updates[k] = body[k]
    if updates:
        await db.execute(update(Driver).where(Driver.id == driver_id).values(**updates))
        await db.commit()
    return {"ok": True}


@router.patch("/orders/route-assign", dependencies=[Depends(get_current_admin)])
async def route_assign(body: dict, db: AsyncSession = Depends(get_db)):
    order_ids = body.get("order_ids", [])
    route_group = body.get("route_group")
    stop_orders = body.get("stop_orders", {})
    for oid in order_ids:
        updates = {}
        if route_group is not None:
            updates["route_group"] = route_group
        if str(oid) in stop_orders:
            updates["stop_order"] = stop_orders[str(oid)]
        if "driver_id" in body:
            updates["assigned_driver_id"] = body["driver_id"]
        if updates:
            result = await db.execute(update(DeliveryDay).where(DeliveryDay.id == oid).values(**updates))
            if result.rowcount == 0:
                await db.execute(update(Order).where(Order.id == oid).values(**updates))
    await db.commit()
    return {"ok": True}


@router.post("/delivery/assign-driver", dependencies=[Depends(get_current_admin)])
async def assign_driver_to_route(body: dict, db: AsyncSession = Depends(get_db)):
    route_group = body.get("route_group")
    driver_id = body.get("driver_id")
    date = body.get("date")
    if not route_group or not driver_id:
        return {"ok": False, "msg": "请选择路线和司机"}
    q = update(DeliveryDay).where(DeliveryDay.route_group == route_group)
    if date:
        q = q.where(DeliveryDay.delivery_date == date)
    await db.execute(q.values(assigned_driver_id=driver_id))
    await db.commit()
    return {"ok": True}


@router.get("/delivery/export", dependencies=[Depends(get_current_admin)])
async def export_delivery(date: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    import csv
    import io

    from fastapi.responses import StreamingResponse

    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    rows = (await db.execute(
        select(DeliveryDay, Order)
        .join(Order, DeliveryDay.order_id == Order.id)
        .where(
            DeliveryDay.delivery_date == date,
            DeliveryDay.status.in_(["scheduled", "delivered"]),
            Order.status.in_(["active", "delivering"]),
            Order.pay_status == "paid",
        )
        .order_by(DeliveryDay.route_group, DeliveryDay.stop_order, DeliveryDay.suburb)
    )).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "order_no", "customer_name", "phone", "address", "unit_number", "street_address",
        "suburb", "postcode", "state", "delivery_note", "route_group", "stop_order",
        "drink_choice", "wechat", "placement_image",
    ])
    for d, o in rows:
        writer.writerow([
            d.order_no, d.customer_name, d.phone, d.address,
            d.unit_number or "", d.street_address or "",
            d.suburb, d.postcode or "", d.state or "",
            d.delivery_note or "", d.route_group or "",
            d.stop_order or "", d.drink_choice or "",
            o.wechat or "", d.placement_image or "",
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=delivery_{date or 'all'}.csv"},
    )


# ============ 用户 ============
@router.get("/users", dependencies=[Depends(get_current_admin)])
async def list_users(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(User).order_by(User.total_spent.desc()).limit(500))).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.patch("/users/{uid}", dependencies=[Depends(get_current_admin)])
async def update_user(uid: int, body: dict, db: AsyncSession = Depends(get_db)):
    updates = {}
    for k in ("internal_note", "default_note", "default_placement_image"):
        if k in body:
            updates[k] = body[k]
    if updates:
        await db.execute(update(User).where(User.id == uid).values(**updates))
        await db.commit()
    return {"ok": True}


def _admin_addr_dict(a: UserAddress) -> dict:
    return {
        "id": a.id,
        "user_id": a.user_id,
        "label": a.label,
        "contact_name": a.contact_name,
        "contact_phone": a.contact_phone,
        "contact_wechat": a.contact_wechat,
        "suburb": a.suburb,
        "address": a.address,
        "unit_number": a.unit_number,
        "street_address": a.street_address,
        "postcode": a.postcode,
        "state": a.state,
        "country": a.country,
        "delivery_note": a.delivery_note,
        "placement_image": a.placement_image,
        "is_default": a.is_default,
        "created_at": a.created_at,
    }


def _admin_address_required_error(body: dict) -> Optional[str]:
    required = (
        ("contact_name", "姓名"),
        ("contact_phone", "联系电话"),
        ("contact_wechat", "微信"),
        ("address", "完整地址"),
        ("suburb", "suburb"),
        ("postcode", "postcode"),
    )
    missing = [label for key, label in required if not str(body.get(key) or "").strip()]
    if missing:
        return "请补全：" + "、".join(missing)
    phone = normalize_phone(str(body.get("contact_phone") or ""))
    if not is_valid_phone(phone):
        return "联系电话格式不正确，请填写澳洲 04xx 手机号或中国手机号"
    postcode = str(body.get("postcode") or "").strip()
    if postcode and (not postcode.isdigit() or len(postcode) != 4):
        return "postcode 格式不正确，请填写 4 位数字"
    return None


async def _admin_sync_user_contact_from_address(db: AsyncSession, user: User, body: dict) -> None:
    phone = normalize_phone(str(body.get("contact_phone") or ""))
    updates = {
        "name": str(body.get("contact_name") or user.name).strip() or user.name,
        "wechat": str(body.get("contact_wechat") or user.wechat or "").strip() or user.wechat,
        "suburb": str(body.get("suburb") or user.suburb or "").strip() or user.suburb,
        "address": str(body.get("address") or user.address or "").strip() or user.address,
    }
    if phone and is_valid_phone(phone) and str(user.phone or "").startswith("email_"):
        phone_owner = (await db.execute(
            select(User.id).where(User.phone == phone, User.id != user.id)
        )).scalar_one_or_none()
        if not phone_owner:
            updates["phone"] = phone
    await db.execute(update(User).where(User.id == user.id).values(**updates))


@router.get("/users/{uid}/addresses", dependencies=[Depends(get_current_admin)])
async def admin_list_user_addresses(uid: int, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(
        select(UserAddress).where(UserAddress.user_id == uid)
        .order_by(UserAddress.is_default.desc(), UserAddress.created_at.desc())
    )).scalars().all()
    return {"ok": True, "data": [_admin_addr_dict(r) for r in rows]}


@router.post("/users/{uid}/addresses", dependencies=[Depends(get_current_admin)])
async def admin_create_user_address(uid: int, body: dict, db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == uid))).scalar_one_or_none()
    if not user:
        return {"ok": False, "msg": "用户不存在"}
    required_error = _admin_address_required_error(body)
    if required_error:
        return {"ok": False, "msg": required_error}
    body["contact_phone"] = normalize_phone(str(body.get("contact_phone") or ""))
    count = (await db.execute(
        select(func.count()).select_from(UserAddress).where(UserAddress.user_id == uid)
    )).scalar() or 0
    make_default = bool(body.get("is_default")) or count == 0
    if make_default:
        await db.execute(update(UserAddress).where(UserAddress.user_id == uid).values(is_default=False))
    addr = UserAddress(
        user_id=uid,
        label=body.get("label", ""),
        contact_name=body.get("contact_name"),
        contact_phone=body.get("contact_phone"),
        contact_wechat=body.get("contact_wechat"),
        suburb=body.get("suburb", ""),
        address=body.get("address", ""),
        unit_number=body.get("unit_number"),
        street_address=body.get("street_address"),
        postcode=body.get("postcode"),
        state=body.get("state"),
        country=body.get("country") or "Australia",
        delivery_note=body.get("delivery_note"),
        placement_image=body.get("placement_image"),
        is_default=make_default,
    )
    db.add(addr)
    if make_default:
        await _admin_sync_user_contact_from_address(db, user, body)
    await db.commit()
    await db.refresh(addr)
    return {"ok": True, "data": _admin_addr_dict(addr)}


@router.patch("/users/{uid}/addresses/{addr_id}", dependencies=[Depends(get_current_admin)])
async def admin_update_user_address(uid: int, addr_id: int, body: dict, db: AsyncSession = Depends(get_db)):
    addr = (await db.execute(
        select(UserAddress).where(UserAddress.id == addr_id, UserAddress.user_id == uid)
    )).scalar_one_or_none()
    if not addr:
        return {"ok": False, "msg": "地址不存在"}
    if body.get("is_default"):
        await db.execute(update(UserAddress).where(UserAddress.user_id == uid).values(is_default=False))
    if set(body.keys()) - {"is_default"}:
        merged = {
            "contact_name": body.get("contact_name", addr.contact_name),
            "contact_phone": body.get("contact_phone", addr.contact_phone),
            "contact_wechat": body.get("contact_wechat", addr.contact_wechat),
            "address": body.get("address", addr.address),
            "suburb": body.get("suburb", addr.suburb),
            "postcode": body.get("postcode", addr.postcode),
        }
        required_error = _admin_address_required_error(merged)
        if required_error:
            return {"ok": False, "msg": required_error}
    if "contact_phone" in body:
        body["contact_phone"] = normalize_phone(str(body.get("contact_phone") or ""))
    for k in (
        "label", "contact_name", "contact_phone", "contact_wechat",
        "suburb", "address", "unit_number", "street_address",
        "postcode", "state", "country", "delivery_note", "placement_image", "is_default",
    ):
        if k in body:
            setattr(addr, k, body[k])
    if addr.is_default or body.get("is_default"):
        user = (await db.execute(select(User).where(User.id == uid))).scalar_one_or_none()
        if user:
            await _admin_sync_user_contact_from_address(db, user, {
                "contact_name": addr.contact_name,
                "contact_phone": addr.contact_phone,
                "contact_wechat": addr.contact_wechat,
                "suburb": addr.suburb,
                "address": addr.address,
            })
    await db.commit()
    return {"ok": True}


@router.delete("/users/{uid}/addresses/{addr_id}", dependencies=[Depends(get_current_admin)])
async def admin_delete_user_address(uid: int, addr_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(delete(UserAddress).where(UserAddress.id == addr_id, UserAddress.user_id == uid))
    await db.commit()
    if result.rowcount == 0:
        return {"ok": False, "msg": "地址不存在"}
    return {"ok": True}


# ============ 财务 ============
@router.get("/finance", dependencies=[Depends(get_current_admin)])
async def finance(db: AsyncSession = Depends(get_db)):
    totals = (await db.execute(text("""
        SELECT
            SUM(CASE WHEN pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END) AS revenue_paid,
            SUM(CASE WHEN pay_status='paid' AND pay_method='stripe' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END) AS stripe_paid,
            SUM(CASE WHEN pay_status='paid' AND pay_method IN ('cash','transfer','payid','wechat','alipay','redeem') AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END) AS cash_paid,
            SUM(CASE WHEN pay_status='paid' AND pay_method='redeem' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END) AS redeem_paid_value,
            SUM(CASE WHEN pay_status='cash_due' AND status NOT IN ('cancelled') THEN amount ELSE 0 END) AS cash_due,
            SUM(CASE WHEN plan_code='weekly' AND pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END) AS weekly_revenue,
            SUM(CASE WHEN plan_code='monthly' AND pay_status='paid' AND status NOT IN ('cancelled', 'exception') THEN amount ELSE 0 END) AS monthly_revenue,
            SUM(CASE WHEN redeem_code IS NOT NULL AND status NOT IN ('cancelled', 'exception') THEN discount ELSE 0 END) AS redeem_offset,
            SUM(CASE WHEN status NOT IN ('cancelled', 'exception') THEN discount ELSE 0 END) AS total_discount,
            SUM(CASE WHEN pay_status='refunded' THEN CASE WHEN refund_amount IS NOT NULL AND refund_amount > 0 THEN refund_amount ELSE amount END ELSE 0 END) AS refunded_amount,
            SUM(CASE WHEN pay_status='refunded' THEN 1 ELSE 0 END) AS refunded_count
        FROM orders WHERE parent_order_id IS NULL
    """))).mappings().first()

    by_method = (await db.execute(text("""
        SELECT pay_method, COUNT(*) AS count, SUM(amount) AS amount
        FROM orders
        WHERE status NOT IN ('cancelled', 'exception') AND pay_status='paid' AND parent_order_id IS NULL
        GROUP BY pay_method
    """))).mappings().all()

    cash_due_list = (await db.execute(text("""
        SELECT order_no, customer_name, phone, amount, suburb, cycle_start FROM orders
        WHERE pay_status='cash_due' AND status NOT IN ('cancelled') AND parent_order_id IS NULL
        ORDER BY created_at DESC LIMIT 100
    """))).mappings().all()

    return {"ok": True, "data": {
        "totals": dict(totals) if totals else {},
        "byMethod": [dict(r) for r in by_method],
        "cashDue": [dict(r) for r in cash_due_list],
    }}


# ============ 站点内容 ============
@router.get("/content", dependencies=[Depends(get_current_admin)])
async def admin_content(group: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    q = select(SiteContent)
    if group:
        q = q.where(SiteContent.group == group)
    q = q.order_by(SiteContent.group, SiteContent.sort_order, SiteContent.key)
    rows = (await db.execute(q)).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


async def _upsert_content(key: str, body: dict, db: AsyncSession):
    existing = (await db.execute(select(SiteContent).where(SiteContent.key == key))).scalar_one_or_none()
    values = {"value": body["value"]}
    if "group" in body:
        values["group"] = body["group"]
    if "sort_order" in body:
        values["sort_order"] = body["sort_order"]
    if "category" in body:
        values["category"] = body["category"]
    if existing:
        await db.execute(update(SiteContent).where(SiteContent.key == key).values(**values))
    else:
        db.add(SiteContent(
            key=key,
            value=body["value"],
            group=body.get("group", "general"),
            sort_order=body.get("sort_order", 0),
            category=body.get("category"),
        ))
    await db.commit()


@router.put("/content/{key}", dependencies=[Depends(get_current_admin)])
async def put_content(key: str, body: dict, db: AsyncSession = Depends(get_db)):
    await _upsert_content(key, body, db)
    return {"ok": True}


@router.patch("/content/{key}", dependencies=[Depends(get_current_admin)])
async def upsert_content(key: str, body: dict, db: AsyncSession = Depends(get_db)):
    await _upsert_content(key, body, db)
    return {"ok": True}


# ============ 配送区域 ============
@router.get("/areas", dependencies=[Depends(get_current_admin)])
async def list_areas(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(DeliveryArea).order_by(DeliveryArea.sort_order, DeliveryArea.id))).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.post("/areas", dependencies=[Depends(get_current_admin)])
async def create_area(body: dict, db: AsyncSession = Depends(get_db)):
    db.add(DeliveryArea(
        suburb=body["suburb"],
        postcode=body.get("postcode"),
        status=body.get("status", "open"),
        sort_order=body.get("sort_order", 99),
    ))
    await db.commit()
    return {"ok": True}


@router.patch("/areas/reorder", dependencies=[Depends(get_current_admin)])
async def reorder_areas(body: dict, db: AsyncSession = Depends(get_db)):
    items = body.get("items")
    if not isinstance(items, list) or not items:
        return {"ok": False, "msg": "请提交要保存的区域顺序"}

    normalized: list[tuple[int, int]] = []
    seen_ids: set[int] = set()
    for idx, item in enumerate(items):
        try:
            area_id = int(item.get("id"))
            sort_order = int(item.get("sort_order", (idx + 1) * 10))
        except (TypeError, ValueError, AttributeError):
            return {"ok": False, "msg": "区域排序数据格式不正确"}
        if area_id in seen_ids:
            return {"ok": False, "msg": "区域排序包含重复区域"}
        seen_ids.add(area_id)
        normalized.append((area_id, sort_order))

    existing_ids = set((await db.execute(
        select(DeliveryArea.id).where(DeliveryArea.id.in_([area_id for area_id, _ in normalized]))
    )).scalars().all())
    if existing_ids != seen_ids:
        return {"ok": False, "msg": "部分配送区域不存在，请刷新后重试"}

    for area_id, sort_order in normalized:
        await db.execute(
            update(DeliveryArea)
            .where(DeliveryArea.id == area_id)
            .values(sort_order=sort_order)
        )
    await db.commit()
    return {"ok": True}


@router.patch("/areas/{aid}", dependencies=[Depends(get_current_admin)])
async def update_area(aid: int, body: dict, db: AsyncSession = Depends(get_db)):
    updates = {}
    for k in ("suburb", "postcode", "status", "sort_order"):
        if k in body:
            updates[k] = body[k]
    if updates:
        await db.execute(update(DeliveryArea).where(DeliveryArea.id == aid).values(**updates))
        await db.commit()
    return {"ok": True}


@router.delete("/areas/{aid}", dependencies=[Depends(get_current_admin)])
async def delete_area(aid: int, db: AsyncSession = Depends(get_db)):
    await db.execute(delete(DeliveryArea).where(DeliveryArea.id == aid))
    await db.commit()
    return {"ok": True}


# ============ SMS 配置 ============
def _mask_credentials(creds_token: Optional[str]) -> dict:
    if not creds_token:
        return {}
    try:
        raw = decrypt_credentials(creds_token)
    except Exception:
        return {"_error": "decrypt_failed"}
    masked = {}
    for k, v in raw.items():
        s = str(v)
        masked[k] = ("****" + s[-4:]) if len(s) > 4 else "****"
    return masked


@router.get("/sms-config", dependencies=[Depends(get_current_admin)])
async def list_sms_config(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(SmsConfig).order_by(SmsConfig.provider))).scalars().all()
    data = []
    for r in rows:
        d = _row_dict(r)
        d["credentials"] = _mask_credentials(r.credentials)
        data.append(d)
    return {"ok": True, "data": data}


@router.post("/sms-config", dependencies=[Depends(get_current_admin)])
async def upsert_sms_config(body: dict, admin=Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    provider = body.get("provider", "")
    if provider not in ("twilio", "aliyun", "tencent", "email", "dry_run"):
        return {"ok": False, "msg": "不支持的 SMS 平台"}
    creds = body.get("credentials", {})
    encrypted = encrypt_credentials(creds) if creds else None
    existing = (await db.execute(
        select(SmsConfig).where(SmsConfig.provider == provider)
    )).scalar_one_or_none()
    if existing:
        updates = {"updated_by": admin.get("username", "")}
        if encrypted:
            updates["credentials"] = encrypted
        if "sign_name" in body:
            updates["sign_name"] = body["sign_name"]
        if "template_id" in body:
            updates["template_id"] = body["template_id"]
        await db.execute(update(SmsConfig).where(SmsConfig.id == existing.id).values(**updates))
    else:
        db.add(SmsConfig(
            provider=provider,
            credentials=encrypted,
            sign_name=body.get("sign_name", ""),
            template_id=body.get("template_id", ""),
            updated_by=admin.get("username", ""),
        ))
    await db.commit()
    return {"ok": True}


@router.patch("/sms-config/{config_id}/activate", dependencies=[Depends(get_current_admin)])
async def activate_sms_config(config_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(update(SmsConfig).values(is_active=False))
    result = await db.execute(
        update(SmsConfig).where(SmsConfig.id == config_id).values(is_active=True)
    )
    await db.commit()
    if result.rowcount == 0:
        return {"ok": False, "msg": "配置不存在"}
    return {"ok": True}


@router.post("/sms-config/test", dependencies=[Depends(get_current_admin)])
async def test_sms_send(body: dict, db: AsyncSession = Depends(get_db)):
    phone = body.get("phone", "")
    if not phone:
        return {"ok": False, "msg": "请输入手机号"}
    try:
        await send_sms(phone, "123456", db)
        return {"ok": True, "msg": "测试短信已发送"}
    except Exception as e:
        return {"ok": False, "msg": f"发送失败: {str(e)}"}
