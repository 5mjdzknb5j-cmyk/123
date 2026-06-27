import logging
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

import stripe
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..database import get_db
from ..models import Order
from ..security import rate_limit
from ..services.delivery_schedule import activate_order

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/payment")


@router.get("/config")
async def payment_config():
    enabled = bool(settings.STRIPE_PUBLISHABLE_KEY and settings.STRIPE_SECRET_KEY)
    return {
        "ok": True,
        "data": {
            "stripe_enabled": enabled,
            "publishable_key": settings.STRIPE_PUBLISHABLE_KEY if enabled else "",
        },
    }


@router.get("/status")
async def payment_status(order_no: str, request: Request, db: AsyncSession = Depends(get_db)):
    rate_limit(request, "payment-status", order_no, limit=30, window_seconds=300, block_seconds=300)
    order = await _get_pending_order(order_no, db)
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    return {
        "ok": True,
        "data": {
            "order_no": order.order_no,
            "pay_status": order.pay_status,
            "amount": float(order.amount or 0),
            "plan_name": order.plan_name,
        },
    }


async def _get_pending_order(order_no: str, db: AsyncSession) -> Optional[Order]:
    order = (
        await db.execute(select(Order).where(Order.order_no == order_no))
    ).scalar_one_or_none()
    return order


def _amount_cents(order: Order) -> int:
    amount = Decimal(str(order.amount or 0))
    return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _site_url(body: dict) -> Optional[str]:
    configured = settings.PUBLIC_SITE_URL.strip().rstrip("/")
    if configured:
        return configured
    if settings.is_production:
        return None
    fallback = str(body.get("base_url") or "").strip().rstrip("/")
    return fallback or None


def _stripe_metadata_value(obj, key: str) -> Optional[str]:
    metadata = getattr(obj, "metadata", {}) or {}
    if isinstance(metadata, dict):
        return metadata.get(key)
    return getattr(metadata, key, None)


def _stripe_payment_matches_order(obj, order: Order) -> bool:
    if _stripe_metadata_value(obj, "order_no") != order.order_no:
        return False
    currency = str(getattr(obj, "currency", "") or "").lower()
    if currency and currency != "aud":
        return False
    amount = getattr(obj, "amount", None)
    if amount is None:
        amount = getattr(obj, "amount_total", None)
    return amount == _amount_cents(order)


@router.post("/create-session")
async def create_checkout_session(request: Request, body: dict, db: AsyncSession = Depends(get_db)):
    order_no = body.get("order_no", "")
    if not order_no:
        return {"ok": False, "msg": "缺少订单号"}
    rate_limit(request, "stripe-session", order_no, limit=10, window_seconds=600, block_seconds=600)

    order = await _get_pending_order(order_no, db)
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.pay_status == "paid":
        return {"ok": False, "msg": "该订单已支付"}

    if not settings.STRIPE_SECRET_KEY:
        return {"ok": False, "msg": "Stripe 未配置"}

    stripe.api_key = settings.STRIPE_SECRET_KEY

    amount_cents = _amount_cents(order)
    if amount_cents <= 0:
        return {"ok": False, "msg": "订单金额无效"}

    base_url = _site_url(body)
    if not base_url:
        return {"ok": False, "msg": "支付域名未配置"}
    success_url = f"{base_url}/payment/success?order_no={order_no}"
    cancel_url = f"{base_url}/payment/cancel?order_no={order_no}"

    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            currency="aud",
            line_items=[{
                "price_data": {
                    "currency": "aud",
                    "unit_amount": amount_cents,
                    "product_data": {"name": f"饭师傅 - {order.plan_name}"},
                },
                "quantity": 1,
            }],
            metadata={"order_no": order_no},
            success_url=success_url,
            cancel_url=cancel_url,
        )
    except stripe.StripeError as e:
        logger.error("Stripe create session error: %s", e)
        return {"ok": False, "msg": "创建支付会话失败，请稍后重试"}

    await db.execute(
        update(Order).where(Order.id == order.id).values(
            stripe_session_id=session.id,
        )
    )
    await db.commit()

    return {"ok": True, "data": {"checkout_url": session.url, "session_id": session.id}}


@router.post("/create-intent")
async def create_payment_intent(request: Request, body: dict, db: AsyncSession = Depends(get_db)):
    order_no = body.get("order_no", "")
    if not order_no:
        return {"ok": False, "msg": "缺少订单号"}
    rate_limit(request, "stripe-intent", order_no, limit=10, window_seconds=600, block_seconds=600)

    order = await _get_pending_order(order_no, db)
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.pay_status == "paid":
        return {"ok": False, "msg": "该订单已支付"}

    if not settings.STRIPE_SECRET_KEY:
        return {"ok": False, "msg": "Stripe 未配置"}

    stripe.api_key = settings.STRIPE_SECRET_KEY

    amount_cents = _amount_cents(order)
    if amount_cents <= 0:
        return {"ok": False, "msg": "订单金额无效"}

    if order.stripe_payment_intent:
        try:
            pi = stripe.PaymentIntent.retrieve(order.stripe_payment_intent)
            if pi.status in ("requires_payment_method", "requires_confirmation", "requires_action"):
                return {
                    "ok": True,
                    "data": {
                        "client_secret": pi.client_secret,
                        "payment_intent_id": pi.id,
                    },
                }
        except stripe.StripeError:
            pass

    try:
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency="aud",
            metadata={"order_no": order_no},
            automatic_payment_methods={"enabled": True},
        )
    except stripe.StripeError as e:
        logger.error("Stripe create intent error: %s", e)
        return {"ok": False, "msg": "创建支付意图失败，请稍后重试"}

    await db.execute(
        update(Order).where(Order.id == order.id).values(
            stripe_payment_intent=intent.id,
        )
    )
    await db.commit()

    return {
        "ok": True,
        "data": {
            "client_secret": intent.client_secret,
            "payment_intent_id": intent.id,
        },
    }


@router.post("/verify")
async def verify_payment(request: Request, body: dict, db: AsyncSession = Depends(get_db)):
    """Frontend calls this after confirmPayment() succeeds to update DB."""
    order_no = body.get("order_no", "")
    payment_intent_id = body.get("payment_intent_id", "")
    if not order_no:
        return {"ok": False, "msg": "缺少订单号"}
    rate_limit(request, "stripe-verify", order_no, limit=20, window_seconds=600, block_seconds=600)

    order = await _get_pending_order(order_no, db)
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.pay_status == "paid":
        await activate_order(order, db, actor_type="system", actor="stripe_verify")
        await db.commit()
        return {"ok": True, "data": {"already_paid": True}}

    if not settings.STRIPE_SECRET_KEY:
        return {"ok": False, "msg": "Stripe 未配置"}

    stripe.api_key = settings.STRIPE_SECRET_KEY

    pi_id = payment_intent_id or order.stripe_payment_intent
    if not pi_id:
        return {"ok": False, "msg": "找不到支付记录"}

    try:
        pi = stripe.PaymentIntent.retrieve(pi_id)
    except stripe.StripeError as e:
        logger.error("Stripe verify error: %s", e)
        return {"ok": False, "msg": "验证支付状态失败"}

    if pi.status == "succeeded":
        if not _stripe_payment_matches_order(pi, order):
            logger.warning("Stripe verify mismatch: order=%s intent=%s", order_no, pi_id)
            return {"ok": False, "msg": "支付记录与订单不匹配"}
        await db.execute(
            update(Order).where(Order.id == order.id).values(
                pay_status="paid",
                stripe_payment_intent=pi_id,
            )
        )
        order.pay_status = "paid"
        order.stripe_payment_intent = pi_id
        await activate_order(order, db, actor_type="system", actor="stripe_verify")
        await db.commit()
        logger.info("Payment verified: order %s marked as paid", order_no)
        return {"ok": True, "data": {"paid": True}}

    return {"ok": True, "data": {"paid": False, "stripe_status": pi.status}}


@router.post("/webhook")
async def stripe_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    if not settings.STRIPE_WEBHOOK_SECRET:
        return JSONResponse({"error": "webhook not configured"}, status_code=400)

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.SignatureVerificationError) as e:
        logger.warning("Webhook signature verification failed: %s", e)
        return JSONResponse({"error": "invalid signature"}, status_code=400)

    event_type = event["type"]
    data_object = event["data"]["object"]

    order_no = None
    payment_intent_id = None

    if event_type == "checkout.session.completed":
        metadata = getattr(data_object, "metadata", {}) or {}
        order_no = metadata.get("order_no") if isinstance(metadata, dict) else getattr(metadata, "order_no", None)
        payment_intent_id = getattr(data_object, "payment_intent", None)
    elif event_type == "payment_intent.succeeded":
        metadata = getattr(data_object, "metadata", {}) or {}
        order_no = metadata.get("order_no") if isinstance(metadata, dict) else getattr(metadata, "order_no", None)
        payment_intent_id = getattr(data_object, "id", None)
    else:
        return JSONResponse({"status": "ignored"}, status_code=200)

    if not order_no:
        logger.error("Webhook event %s missing order_no in metadata", event_type)
        return JSONResponse({"status": "ok"}, status_code=200)

    order = (
        await db.execute(select(Order).where(Order.order_no == order_no))
    ).scalar_one_or_none()

    if not order:
        logger.error("Webhook: order %s not found", order_no)
        return JSONResponse({"status": "ok"}, status_code=200)

    if not _stripe_payment_matches_order(data_object, order):
        logger.error("Webhook: payment mismatch for order %s event %s", order_no, event_type)
        return JSONResponse({"status": "ok"}, status_code=200)

    if order.pay_status == "paid":
        await activate_order(order, db, actor_type="system", actor="stripe_webhook")
        await db.commit()
        logger.info("Webhook: order %s already paid, skipping", order_no)
        return JSONResponse({"status": "ok"}, status_code=200)

    updates = {"pay_status": "paid"}
    if payment_intent_id:
        updates["stripe_payment_intent"] = payment_intent_id

    await db.execute(update(Order).where(Order.id == order.id).values(**updates))
    order.pay_status = "paid"
    if payment_intent_id:
        order.stripe_payment_intent = payment_intent_id
    await activate_order(order, db, actor_type="system", actor="stripe_webhook")
    await db.commit()

    logger.info("Webhook: order %s marked as paid via %s", order_no, event_type)
    return JSONResponse({"status": "ok"}, status_code=200)
