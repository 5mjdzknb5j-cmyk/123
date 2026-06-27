import json
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Iterable, Optional

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import BatchOperation, DeliveryDay, Menu, Order, OrderChangeLog

DELIVERY_STATUS_ACTIVE = ("scheduled", "delivered", "exception")
DELIVERY_STATUS_NOT_COUNTED = ("paused", "cancelled")
EFFECTIVE_PAY_STATUSES = ("paid",)
ACTIVE_ORDER_STATUS = "active"


def parse_ymd(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def format_ymd(value: date) -> str:
    return value.strftime("%Y-%m-%d")


def week_start_for(value: date) -> date:
    return value - timedelta(days=value.weekday())


def is_business_day(value: date) -> bool:
    return value.weekday() < 5


def delivery_target_days(order: Order) -> int:
    if order.plan_code == "monthly":
        return 20
    if order.plan_code == "weekly":
        return 5
    return 5


def row_dict(obj) -> dict:
    data = {}
    for c in obj.__table__.columns:
        value = getattr(obj, c.name)
        if isinstance(value, datetime):
            data[c.name] = value.isoformat(sep=" ", timespec="seconds")
        elif isinstance(value, Decimal):
            data[c.name] = float(value)
        else:
            data[c.name] = value
    return data


def json_dump(data) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


def restore_datetime_fields(values: dict, fields: Iterable[str]) -> dict:
    for field in fields:
        value = values.get(field)
        if isinstance(value, str) and value:
            try:
                values[field] = datetime.fromisoformat(value)
            except ValueError:
                values.pop(field, None)
    return values


async def log_change(
    db: AsyncSession,
    *,
    action: str,
    order: Optional[Order] = None,
    delivery_day: Optional[DeliveryDay] = None,
    before: Optional[dict] = None,
    after: Optional[dict] = None,
    actor_type: str = "system",
    actor: Optional[str] = None,
    batch_id: Optional[str] = None,
) -> None:
    db.add(OrderChangeLog(
        order_id=order.id if order else None,
        order_no=order.order_no if order else None,
        delivery_day_id=delivery_day.id if delivery_day else None,
        action=action,
        actor_type=actor_type,
        actor=actor,
        before_json=json_dump(before) if before is not None else None,
        after_json=json_dump(after) if after is not None else None,
        batch_id=batch_id,
    ))


async def menu_id_for_date(db: AsyncSession, delivery_date: date) -> Optional[int]:
    week_start = format_ymd(week_start_for(delivery_date))
    day_index = delivery_date.weekday()
    menu = (await db.execute(
        select(Menu.id).where(Menu.week_start == week_start, Menu.day_index == day_index)
    )).scalar_one_or_none()
    return menu


def make_delivery_day(order: Order, delivery_date: date, menu_id: Optional[int], batch_id: Optional[str] = None) -> DeliveryDay:
    return DeliveryDay(
        order_id=order.id,
        order_no=order.order_no,
        delivery_date=format_ymd(delivery_date),
        week_start=format_ymd(week_start_for(delivery_date)),
        day_index=delivery_date.weekday(),
        menu_id=menu_id,
        status="scheduled",
        customer_name=order.customer_name,
        phone=order.phone,
        suburb=order.suburb,
        address=order.address,
        unit_number=order.unit_number,
        street_address=order.street_address,
        postcode=order.postcode,
        state=order.state,
        country=order.country,
        delivery_note=order.delivery_note,
        placement_image=order.placement_image,
        drink_choice=order.drink_choice,
        route_group=order.route_group,
        stop_order=order.stop_order,
        assigned_driver_id=order.assigned_driver_id,
        batch_id=batch_id,
    )


async def ensure_delivery_schedule(
    order: Order,
    db: AsyncSession,
    *,
    batch_id: Optional[str] = None,
) -> int:
    if order.status in ("cancelled", "completed"):
        return 0

    target = delivery_target_days(order)
    existing = (await db.execute(
        select(DeliveryDay).where(DeliveryDay.order_id == order.id).order_by(DeliveryDay.delivery_date)
    )).scalars().all()
    existing_dates = {d.delivery_date for d in existing}
    active_count = sum(1 for d in existing if d.status not in DELIVERY_STATUS_NOT_COUNTED)
    if active_count >= target:
        return 0

    if existing:
        start = parse_ymd(existing[-1].delivery_date) + timedelta(days=1)
    else:
        start = parse_ymd(order.cycle_start)

    created = 0
    cursor = start
    while active_count < target:
        if is_business_day(cursor):
            delivery_date = format_ymd(cursor)
            if delivery_date not in existing_dates:
                menu_id = await menu_id_for_date(db, cursor)
                db.add(make_delivery_day(order, cursor, menu_id, batch_id=batch_id))
                existing_dates.add(delivery_date)
                active_count += 1
                created += 1
        cursor += timedelta(days=1)

    await log_change(
        db,
        action="generate_delivery_days",
        order=order,
        after={"created": created, "target": target},
        batch_id=batch_id,
    )
    return created


async def sync_order_progress(order: Order, db: AsyncSession) -> dict:
    target = delivery_target_days(order)
    delivered = (await db.execute(
        select(func.count()).select_from(DeliveryDay).where(
            DeliveryDay.order_id == order.id,
            DeliveryDay.status == "delivered",
        )
    )).scalar() or 0
    paused = (await db.execute(
        select(func.count()).select_from(DeliveryDay).where(
            DeliveryDay.order_id == order.id,
            DeliveryDay.status == "paused",
        )
    )).scalar() or 0
    exceptions = (await db.execute(
        select(func.count()).select_from(DeliveryDay).where(
            DeliveryDay.order_id == order.id,
            DeliveryDay.status == "exception",
        )
    )).scalar() or 0

    if delivered >= target and order.status != "completed":
        before = row_dict(order)
        await db.execute(update(Order).where(Order.id == order.id).values(status="completed"))
        order.status = "completed"
        await log_change(db, action="auto_complete_order", order=order, before=before, after={"status": "completed"})
    elif delivered < target and order.status == "completed" and payment_is_effective(order):
        before = row_dict(order)
        await db.execute(update(Order).where(Order.id == order.id).values(status=ACTIVE_ORDER_STATUS))
        order.status = ACTIVE_ORDER_STATUS
        await log_change(db, action="reopen_order_progress", order=order, before=before, after={"status": ACTIVE_ORDER_STATUS})

    return {
        "target": target,
        "delivered": int(delivered),
        "paused": int(paused),
        "exceptions": int(exceptions),
        "remaining": max(target - int(delivered), 0),
        "label": f"{int(delivered)}/{target}",
    }


async def activate_order(
    order: Order,
    db: AsyncSession,
    *,
    actor_type: str = "system",
    actor: Optional[str] = None,
    batch_id: Optional[str] = None,
) -> int:
    if order.status in ("cancelled", "completed"):
        return 0

    before = row_dict(order)
    if order.status != ACTIVE_ORDER_STATUS:
        await db.execute(update(Order).where(Order.id == order.id).values(status=ACTIVE_ORDER_STATUS))
        order.status = ACTIVE_ORDER_STATUS
        await log_change(
            db,
            action="activate_order",
            order=order,
            before=before,
            after={**before, "status": ACTIVE_ORDER_STATUS},
            actor_type=actor_type,
            actor=actor,
            batch_id=batch_id,
        )
    return await ensure_delivery_schedule(order, db, batch_id=batch_id)


def payment_is_effective(order: Order) -> bool:
    return order.pay_status in EFFECTIVE_PAY_STATUSES


async def activate_if_paid(
    order: Order,
    db: AsyncSession,
    *,
    actor_type: str = "system",
    actor: Optional[str] = None,
    batch_id: Optional[str] = None,
) -> int:
    if payment_is_effective(order):
        return await activate_order(order, db, actor_type=actor_type, actor=actor, batch_id=batch_id)
    return 0


async def apply_pause(
    order: Order,
    db: AsyncSession,
    pause_from: str,
    pause_to: str,
    *,
    reason: Optional[str] = None,
    batch_id: Optional[str] = None,
) -> int:
    await ensure_delivery_schedule(order, db, batch_id=batch_id)
    before_days = (await db.execute(
        select(DeliveryDay).where(
            DeliveryDay.order_id == order.id,
            DeliveryDay.delivery_date >= pause_from,
            DeliveryDay.delivery_date <= pause_to,
            DeliveryDay.status == "scheduled",
        )
    )).scalars().all()
    paused_count = len(before_days)
    for d in before_days:
        d.status = "paused"
        d.pause_reason = reason
        d.batch_id = batch_id

    await db.execute(update(Order).where(Order.id == order.id).values(pause_from=pause_from, pause_to=pause_to))
    order.pause_from = pause_from
    order.pause_to = pause_to
    await ensure_delivery_schedule(order, db, batch_id=batch_id)
    await log_change(
        db,
        action="pause_order",
        order=order,
        before={"delivery_days": [row_dict(d) for d in before_days]},
        after={"pause_from": pause_from, "pause_to": pause_to, "paused": paused_count, "reason": reason},
        batch_id=batch_id,
    )
    return paused_count


async def cancel_pause(order: Order, db: AsyncSession) -> int:
    paused = (await db.execute(
        select(DeliveryDay).where(DeliveryDay.order_id == order.id, DeliveryDay.status == "paused")
    )).scalars().all()
    future_today = format_ymd(date.today())
    restored = 0
    for d in paused:
        if d.delivery_date >= future_today:
            d.status = "scheduled"
            d.pause_reason = None
            restored += 1
    await db.execute(update(Order).where(Order.id == order.id).values(pause_from=None, pause_to=None))
    order.pause_from = None
    order.pause_to = None
    await log_change(db, action="cancel_pause", order=order, after={"restored": restored})
    return restored


async def mark_delivery_day_status(
    delivery_day: DeliveryDay,
    db: AsyncSession,
    status: str,
    *,
    exception_reason: Optional[str] = None,
) -> None:
    before = row_dict(delivery_day)
    delivery_day.status = status
    if status == "delivered":
        delivery_day.completed_at = datetime.now()
        delivery_day.exception_reason = None
    elif status == "exception":
        delivery_day.exception_reason = exception_reason
    elif status in ("scheduled", "paused", "cancelled"):
        delivery_day.completed_at = None if status != "delivered" else delivery_day.completed_at
        if status != "exception":
            delivery_day.exception_reason = None
    await log_change(
        db,
        action="update_delivery_day_status",
        order=None,
        delivery_day=delivery_day,
        before=before,
        after=row_dict(delivery_day),
    )
    order = (await db.execute(select(Order).where(Order.id == delivery_day.order_id))).scalar_one_or_none()
    if order:
        if status == "paused":
            await ensure_delivery_schedule(order, db)
        await sync_order_progress(order, db)


async def snapshot_orders_and_days(db: AsyncSession, order_ids: Iterable[int]) -> dict:
    ids = list(order_ids)
    orders = []
    days = []
    if ids:
        orders = [row_dict(o) for o in (await db.execute(select(Order).where(Order.id.in_(ids)))).scalars().all()]
        days = [row_dict(d) for d in (await db.execute(select(DeliveryDay).where(DeliveryDay.order_id.in_(ids)))).scalars().all()]
    return {"orders": orders, "delivery_days": days}


async def create_batch_operation(
    db: AsyncSession,
    *,
    action: str,
    before: dict,
    after: dict,
    batch_id: Optional[str] = None,
    actor: Optional[str] = None,
    description: Optional[str] = None,
) -> str:
    batch_id = batch_id or uuid.uuid4().hex
    db.add(BatchOperation(
        batch_id=batch_id,
        action=action,
        description=description,
        before_json=json_dump(before),
        after_json=json_dump(after),
        actor=actor,
    ))
    return batch_id


async def restore_batch_operation(batch: BatchOperation, db: AsyncSession) -> None:
    before = json.loads(batch.before_json or "{}")
    orders = before.get("orders", [])
    order_ids = [o["id"] for o in orders]
    if order_ids:
        await db.execute(delete(DeliveryDay).where(DeliveryDay.order_id.in_(order_ids)))
        for d in before.get("delivery_days", []):
            allowed = {c.name for c in DeliveryDay.__table__.columns}
            values = {k: v for k, v in d.items() if k in allowed}
            values = restore_datetime_fields(values, ("completed_at", "created_at", "updated_at"))
            db.add(DeliveryDay(**values))
        for o in orders:
            allowed = {c.name for c in Order.__table__.columns}
            values = {k: v for k, v in o.items() if k in allowed and k != "id"}
            values = restore_datetime_fields(values, ("created_at", "updated_at"))
            await db.execute(update(Order).where(Order.id == o["id"]).values(**values))
    batch.status = "reverted"
    batch.reverted_at = datetime.now()
