import asyncio
import secrets
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List

from fastapi import APIRouter, Depends, Request
from sqlalchemy import or_, select, text, update, insert
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db, async_session
from ..config import settings
from ..models import Plan, PlanFeature, Cycle, Menu, DeliveryArea, SiteContent, RedeemCode, RedeemUsage, Order, User, ReferralCode, ReferralRecord, DeliveryDay
from ..schemas.public import RedeemValidateRequest, OrderCreateRequest
from ..services.notification import notify_order_created
from ..services.delivery_schedule import activate_if_paid, sync_order_progress
from ..utils import normalize_phone, is_valid_phone
from ..security import rate_limit

router = APIRouter(prefix="/api")

ORDER_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


@router.get("/config")
async def get_public_config():
    return {"ok": True, "data": {
        "google_places_api_key": settings.GOOGLE_PLACES_API_KEY,
    }}


def _gen_order_no() -> str:
    now = datetime.now()
    token = "".join(secrets.choice(ORDER_ALPHABET) for _ in range(5))
    return f"FS-{now.strftime('%y%m%d')}-{token}"


def _redeem_identifiers(phone: Optional[str] = None, email: Optional[str] = None, customer_name: Optional[str] = None) -> set[str]:
    values = {
        normalize_phone(phone or ""),
        str(email or "").strip().lower(),
        str(customer_name or "").strip().lower(),
    }
    return {v for v in values if v}


def _redeem_binding_error(code: RedeemCode, identifiers: set[str]) -> Optional[str]:
    bound_values = {
        normalize_phone(code.bound_phone or ""),
        str(code.bound_customer or "").strip().lower(),
    }
    bound_values = {v for v in bound_values if v}
    if bound_values and identifiers.isdisjoint(bound_values):
        return "这个兑换码已绑定其他客户"
    return None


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


def _order_common_fields(body, plan, cycle, order_no, amount, original_amount, discount,
                          pay_status, redeem_used, parent_order_id=None):
    return dict(
        order_no=order_no, plan_code=body.plan_code, plan_name=plan.name,
        cycle_id=cycle.id, cycle_name=cycle.name,
        cycle_start=cycle.start_date, cycle_end=cycle.end_date,
        amount=amount, original_amount=original_amount, discount=discount,
        customer_name=body.customer_name, phone=body.phone,
        wechat=body.wechat, suburb=body.suburb, address=body.address,
        delivery_note=body.delivery_note, placement_image=body.placement_image,
        email=body.email,
        unit_number=body.unit_number,
        street_address=body.street_address,
        postcode=body.postcode,
        state=body.state,
        country=body.country,
        drink_choice=body.drink_choice,
        pay_method=body.pay_method, pay_status=pay_status,
        redeem_code=redeem_used, status="submitted",
        parent_order_id=parent_order_id,
    )


async def _get_monthly_cycles(db: AsyncSession, start_cycle: Cycle) -> Optional[List[Cycle]]:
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


@router.get("/plans")
async def get_plans(db: AsyncSession = Depends(get_db)):
    plans = (await db.execute(select(Plan).where(Plan.is_active == 1).order_by(Plan.sort_order))).scalars().all()
    features = (await db.execute(select(PlanFeature).where(PlanFeature.is_active == 1).order_by(PlanFeature.sort_order))).scalars().all()
    data = []
    for p in plans:
        d = {c.name: getattr(p, c.name) for c in p.__table__.columns}
        d["features"] = [
            {c.name: getattr(f, c.name) for c in f.__table__.columns}
            for f in features if f.plan_id == p.id
        ]
        data.append(d)
    return {"ok": True, "data": data}


@router.get("/cycles")
async def get_cycles(plan: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())
    open_starts = {
        week_start.strftime("%Y-%m-%d"),
        (week_start + timedelta(days=7)).strftime("%Y-%m-%d"),
    }
    q = select(Cycle).where(Cycle.is_open == 1)
    q = q.where(Cycle.start_date.in_(open_starts))
    if plan:
        q = q.where(Cycle.plan_code == plan)
    q = q.order_by(Cycle.start_date)
    rows = (await db.execute(q)).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.get("/menus/current")
async def get_current_menu(db: AsyncSession = Depends(get_db)):
    sub = select(Menu.week_start).where(Menu.is_published == 1).order_by(Menu.week_start.desc()).limit(1).scalar_subquery()
    rows = (await db.execute(
        select(Menu).where(Menu.is_published == 1, Menu.week_start == sub).order_by(Menu.day_index)
    )).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.get("/menus")
async def get_menus(week: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    if week:
        rows = (await db.execute(select(Menu).where(Menu.week_start == week).order_by(Menu.day_index))).scalars().all()
    else:
        rows = (await db.execute(
            select(Menu).where(Menu.is_published == 1).order_by(Menu.week_start.desc(), Menu.day_index).limit(25)
        )).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.get("/delivery-areas")
async def get_delivery_areas(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(
        select(DeliveryArea).order_by(DeliveryArea.sort_order, DeliveryArea.id)
    )).scalars().all()
    return {"ok": True, "data": [_row_dict(r) for r in rows]}


@router.get("/content")
async def get_content(group: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    q = select(SiteContent)
    if group:
        q = q.where(SiteContent.group == group)
    q = q.order_by(SiteContent.sort_order, SiteContent.key)
    rows = (await db.execute(q)).scalars().all()
    data = {r.key: r.value for r in rows}
    return {"ok": True, "data": data}


@router.post("/redeem/validate")
async def validate_redeem(request: Request, body: RedeemValidateRequest, db: AsyncSession = Depends(get_db)):
    if not body.code:
        return {"ok": False, "msg": "请输入兑换码"}
    rate_limit(request, "redeem-validate", body.code, limit=20, window_seconds=600, block_seconds=600)
    r = (await db.execute(
        select(RedeemCode).where(RedeemCode.code == body.code.strip().upper(), RedeemCode.is_active == 1)
    )).scalar_one_or_none()
    if not r:
        return {"ok": False, "msg": "兑换码不存在"}
    if r.expires_at and r.expires_at < datetime.now():
        return {"ok": False, "msg": "兑换码已过期"}
    if r.used_count >= r.max_use:
        return {"ok": False, "msg": "兑换码已使用"}
    if r.applies_to != "all" and body.plan_code and r.applies_to != body.plan_code:
        return {"ok": False, "msg": "兑换码不适用于该套餐"}
    binding_error = _redeem_binding_error(
        r,
        _redeem_identifiers(body.phone, body.email, body.customer_name),
    )
    if binding_error:
        return {"ok": False, "msg": binding_error}

    discount = 0.0
    pay_status = "pending"
    if r.type == "discount":
        requested_amount = float(body.amount or 0)
        raw_discount = float(r.amount or 0)
        discount = min(raw_discount, requested_amount) if requested_amount > 0 else raw_discount
    elif r.type == "full":
        discount = float(body.amount or 0)
    elif r.type in ("cash_paid", "cash_due"):
        discount = 0.0

    # 业务规则：兑换码只在后台确认现金/转账后发出，客户使用兑换码即视为已收款。
    pay_status = "paid"

    return {"ok": True, "data": {
        "code": r.code, "type": r.type,
        "discount": discount, "pay_status": pay_status, "note": r.note,
    }}


@router.post("/orders")
async def create_order(request: Request, body: OrderCreateRequest, db: AsyncSession = Depends(get_db)):
    body.phone = normalize_phone(body.phone)
    rate_limit(request, "order-create", body.phone or body.email, limit=6, window_seconds=300, block_seconds=900)
    allowed_pay_methods = {"stripe", "redeem", "transfer", "cash", "payid", "wechat", "alipay"}
    if body.pay_method not in allowed_pay_methods:
        return {"ok": False, "msg": "支付方式不正确"}
    if not is_valid_phone(body.phone):
        return {"ok": False, "msg": "手机号格式不正确"}
    if not body.address.strip() or not body.suburb.strip():
        return {"ok": False, "msg": "请填写完整配送地址"}
    if not body.postcode or not body.postcode.strip():
        return {"ok": False, "msg": "地址里需要包含 postcode"}
    if not body.postcode.strip().isdigit() or len(body.postcode.strip()) != 4:
        return {"ok": False, "msg": "postcode 格式不正确，请填写 4 位数字"}
    plan = (await db.execute(select(Plan).where(Plan.code == body.plan_code))).scalar_one_or_none()
    if not plan:
        return {"ok": False, "msg": "套餐不存在"}
    cycle = (await db.execute(select(Cycle).where(Cycle.id == body.cycle_id))).scalar_one_or_none()
    if not cycle:
        return {"ok": False, "msg": "预约周期不存在"}
    if cycle.plan_code != plan.code:
        return {"ok": False, "msg": "所选周期和套餐不匹配，请重新选择"}

    amount = Decimal(str(plan.price))
    discount = Decimal(0)
    pay_status = "pending"
    redeem_used: Optional[str] = None

    duplicate_filters = [
        Order.phone == body.phone,
        Order.plan_code == plan.code,
        Order.cycle_id == cycle.id,
        Order.customer_name == body.customer_name,
        Order.address == body.address,
        Order.email == (body.email.strip().lower() if body.email else ""),
        Order.pay_method == body.pay_method,
        Order.parent_order_id.is_(None),
        Order.status != "cancelled",
        Order.pay_status != "refunded",
    ]
    if body.redeem_code:
        duplicate_filters.append(Order.redeem_code == body.redeem_code.strip().upper())
    else:
        duplicate_filters.append(or_(Order.redeem_code.is_(None), Order.redeem_code == ""))
    duplicate_order = (await db.execute(
        select(Order).where(*duplicate_filters).order_by(Order.id.desc()).limit(1)
    )).scalars().first()
    if duplicate_order:
        return {"ok": True, "data": {
            "order_no": duplicate_order.order_no,
            "amount": duplicate_order.amount,
            "pay_status": duplicate_order.pay_status,
            "pay_method": duplicate_order.pay_method,
            "duplicate": True,
        }}

    if body.pay_method == "redeem" or body.redeem_code:
        if not body.redeem_code:
            return {"ok": False, "msg": "请输入兑换码"}
        r = (await db.execute(
            select(RedeemCode).where(RedeemCode.code == body.redeem_code.strip().upper(), RedeemCode.is_active == 1)
        )).scalar_one_or_none()
        if not r:
            return {"ok": False, "msg": "兑换码无效"}
        if r.used_count >= r.max_use:
            return {"ok": False, "msg": "兑换码已使用"}
        if r.expires_at and r.expires_at < datetime.now():
            return {"ok": False, "msg": "兑换码已过期"}
        if r.applies_to != "all" and r.applies_to != body.plan_code:
            return {"ok": False, "msg": "兑换码不适用于该套餐"}
        binding_error = _redeem_binding_error(
            r,
            _redeem_identifiers(body.phone, body.email, body.customer_name),
        )
        if binding_error:
            return {"ok": False, "msg": binding_error}
        if r.type == "discount":
            discount = min(Decimal(str(r.amount or 0)), amount)
        elif r.type == "full":
            discount = amount
        elif r.type in ("cash_paid", "cash_due"):
            discount = Decimal(0)
        # 业务规则：兑换码代表后台已收款后发出的凭证，兑换下单直接进入已收款。
        pay_status = "paid"
        redeem_used = r.code

    if body.pay_method == "cash" and not redeem_used:
        pay_status = "cash_due"

    final_amount = max(Decimal(0), amount - discount)
    used_order_nos: set[str] = set()
    order_no = await _new_order_no(db, used_order_nos)

    cycles_to_book = [cycle]
    if body.plan_code == "monthly":
        monthly_cycles = await _get_monthly_cycles(db, cycle)
        if not monthly_cycles:
            return {"ok": False, "msg": "该起始周后续配送周期不足 4 周，请选择其他起始日期"}
        cycles_to_book = monthly_cycles

    parent_order = Order(**_order_common_fields(
        body, plan, cycles_to_book[0], order_no,
        final_amount, plan.price, discount, pay_status, redeem_used,
    ))
    db.add(parent_order)
    await db.flush()

    for child_cycle in cycles_to_book[1:]:
        db.add(Order(**_order_common_fields(
            body, plan, child_cycle, await _new_order_no(db, used_order_nos),
            Decimal(0), Decimal(0), Decimal(0), pay_status, None,
            parent_order_id=parent_order.id,
        )))

    if redeem_used:
        now = datetime.now()
        bound_customer = f"{body.customer_name} {body.phone}".strip()
        redeem_update = await db.execute(update(RedeemCode).where(
            RedeemCode.code == redeem_used,
            RedeemCode.is_active == 1,
            RedeemCode.used_count < RedeemCode.max_use,
        ).values(
            used_count=RedeemCode.used_count + 1,
            bound_phone=body.phone,
            bound_order_no=order_no,
            bound_customer=bound_customer,
            used_at=now,
        ))
        if redeem_update.rowcount != 1:
            await db.rollback()
            return {"ok": False, "msg": "兑换码已使用，请刷新后重试"}
        db.add(RedeemUsage(code=redeem_used, order_no=order_no, used_at=now))

    for c in cycles_to_book:
        await db.execute(update(Cycle).where(Cycle.id == c.id).values(
            ordered_count=Cycle.ordered_count + 1
        ))

    await activate_if_paid(parent_order, db, actor_type="system", actor="order_create")

    user_filters = [User.phone == body.phone]
    if body.email:
        user_filters.insert(0, User.email == body.email.strip().lower())
    user = (await db.execute(select(User).where(or_(*user_filters)).order_by(User.id))).scalars().first()
    if user:
        user_updates = dict(
            name=body.customer_name,
            wechat=body.wechat or user.wechat,
            suburb=body.suburb, address=body.address,
            default_note=body.delivery_note or user.default_note,
            default_placement_image=body.placement_image or user.default_placement_image,
            total_orders=User.total_orders + 1,
            total_spent=User.total_spent + final_amount,
        )
        if body.email and not user.email:
            user_updates["email"] = body.email.strip().lower()
        phone_owner = (await db.execute(
            select(User.id).where(User.phone == body.phone, User.id != user.id)
        )).scalars().first()
        if not phone_owner and user.phone.startswith("email_"):
            user_updates["phone"] = body.phone
        await db.execute(update(User).where(User.id == user.id).values(**user_updates))
    else:
        db.add(User(
            phone=body.phone, name=body.customer_name,
            email=body.email.strip().lower() if body.email else None,
            wechat=body.wechat, suburb=body.suburb, address=body.address,
            default_note=body.delivery_note, default_placement_image=body.placement_image,
            total_orders=1, total_spent=final_amount,
        ))

    await db.commit()
    await db.refresh(parent_order)

    if getattr(body, "referral_code", None):
        ref = (await db.execute(
            select(ReferralCode).where(ReferralCode.code == body.referral_code.strip().upper())
        )).scalar_one_or_none()
        if ref:
            db.add(ReferralRecord(
                referrer_user_id=ref.user_id,
                referee_order_no=order_no,
                referee_name=body.customer_name,
            ))
            await db.commit()

    async def _notify():
        async with async_session() as s:
            await notify_order_created(parent_order, s)

    asyncio.create_task(_notify())

    response_data = {
        "order_no": order_no, "amount": final_amount,
        "pay_status": pay_status, "pay_method": body.pay_method,
    }
    if body.plan_code == "monthly":
        response_data["weeks"] = [
            {"cycle_name": c.name, "cycle_start": c.start_date, "cycle_end": c.end_date}
            for c in cycles_to_book
        ]

    return {"ok": True, "data": response_data}


@router.get("/orders/lookup")
async def lookup_order(
    request: Request,
    order_no: Optional[str] = None,
    phone: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    rate_key = f"{order_no or ''}:{phone or ''}"
    rate_limit(request, "order-lookup", rate_key, limit=20, window_seconds=600, block_seconds=600)
    if not order_no or not phone:
        return {"ok": False, "msg": "请输入订单号和手机号"}
    order = (await db.execute(
        select(Order).where(Order.order_no == order_no, Order.phone == phone)
    )).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "未找到订单，请检查订单号和手机号"}
    menus = (await db.execute(
        select(Menu).where(Menu.week_start == order.cycle_start).order_by(Menu.day_index)
    )).scalars().all()
    progress = await sync_order_progress(order, db)
    delivery_days = (await db.execute(
        select(DeliveryDay.delivery_date, DeliveryDay.status)
        .where(DeliveryDay.order_id == order.id)
        .order_by(DeliveryDay.delivery_date)
    )).all()
    await db.commit()
    return {"ok": True, "data": {
        "order": _row_dict(order),
        "menu": [_row_dict(m) for m in menus],
        "progress": progress,
        "delivery_days": [dict(r._mapping) for r in delivery_days],
    }}


@router.get("/orders/mine")
async def my_orders(phone: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    return {"ok": False, "msg": "请登录后在我的订单查看"}


def _row_dict(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
