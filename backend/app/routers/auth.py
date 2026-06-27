import random
import string
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import or_, select, update, delete, func as sa_func, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..config import settings
from ..auth import create_token, get_current_user
from ..models import User, SmsCode, EmailCode, Order, UserAddress, ReferralCode, ReferralRecord, DeliveryDay, RedeemCode
from ..services.delivery_schedule import apply_pause, cancel_pause as cancel_order_pause, sync_order_progress
from ..schemas.user_auth import (
    SmsSendRequest, SmsVerifyRequest,
    EmailSendRequest, EmailVerifyRequest,
    GoogleLoginRequest, AppleLoginRequest,
    UserUpdateRequest,
)
from ..utils import normalize_phone, is_valid_phone
from ..sms import send_sms
from ..email import send_email_code
from ..security import rate_limit

router = APIRouter(prefix="/api/auth")
DEV_EMAILS = {"test@fanshifu.com", "dev@fanshifu.com"}


@router.get("/config")
async def auth_config():
    from ..config import settings as cfg
    methods = [m.strip() for m in cfg.AUTH_METHODS.split(",") if m.strip()]
    return {"ok": True, "data": {
        "methods": methods,
        "require_login_to_order": cfg.AUTH_REQUIRE_LOGIN_TO_ORDER,
        "allow_dev_login": cfg.ALLOW_DEV_LOGIN,
    }}


def _user_dict(u: User) -> dict:
    return {
        "id": u.id, "phone": u.phone, "name": u.name,
        "email": u.email, "wechat": u.wechat,
        "avatar_url": u.avatar_url,
        "suburb": u.suburb, "address": u.address,
        "default_note": u.default_note,
        "default_placement_image": u.default_placement_image,
        "total_orders": u.total_orders, "total_spent": float(u.total_spent or 0),
        "created_at": str(u.created_at) if u.created_at else None,
    }


def _coupon_status(coupon: RedeemCode, used_codes: set[str]) -> tuple[str, str]:
    now = datetime.now()
    if coupon.code in used_codes or int(coupon.used_count or 0) >= int(coupon.max_use or 1):
        return "used", "已使用"
    if not coupon.is_active:
        return "inactive", "已作废"
    if coupon.expires_at and coupon.expires_at < now:
        return "expired", "已过期"
    return "available", "可使用"


def _coupon_dict(coupon: RedeemCode, used_codes: set[str], used_orders: dict[str, str]) -> dict:
    status, status_label = _coupon_status(coupon, used_codes)
    return {
        "code": coupon.code,
        "type": coupon.type,
        "amount": float(coupon.amount or 0),
        "applies_to": coupon.applies_to,
        "max_use": coupon.max_use,
        "used_count": coupon.used_count,
        "expires_at": str(coupon.expires_at) if coupon.expires_at else None,
        "note": coupon.note,
        "remark": coupon.remark,
        "status": status,
        "status_label": status_label,
        "used_order_no": used_orders.get(coupon.code),
    }


def _user_coupon_identifiers(user: User) -> set[str]:
    values = {
        str(user.phone or "").strip(),
        str(user.email or "").strip().lower(),
        str(user.name or "").strip(),
    }
    return {v for v in values if v}


# ============ SMS 发送 ============
@router.post("/sms/send")
async def sms_send(request: Request, body: SmsSendRequest, db: AsyncSession = Depends(get_db)):
    phone = normalize_phone(body.phone)
    rate_limit(request, "sms-send", phone, limit=6, window_seconds=3600, block_seconds=900)
    if not is_valid_phone(phone):
        return {"ok": False, "msg": "手机号格式不正确"}

    now = datetime.now(timezone.utc)

    recent = (await db.execute(
        select(sa_func.count()).select_from(SmsCode)
        .where(SmsCode.phone == phone, SmsCode.created_at > now - timedelta(seconds=60))
    )).scalar() or 0
    if recent > 0:
        return {"ok": False, "msg": "请求过于频繁，请60秒后再试"}

    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    daily = (await db.execute(
        select(sa_func.count()).select_from(SmsCode)
        .where(SmsCode.phone == phone, SmsCode.created_at > today_start)
    )).scalar() or 0
    if daily >= 10:
        return {"ok": False, "msg": "今日验证码次数已达上限"}

    await db.execute(
        delete(SmsCode).where(
            SmsCode.phone == phone,
            (SmsCode.expires_at < now) | (SmsCode.used == True)  # noqa: E712
        )
    )

    code = f"{random.randint(0, 999999):06d}"
    db.add(SmsCode(phone=phone, code=code, expires_at=now + timedelta(minutes=5)))
    await db.commit()

    try:
        await send_sms(phone, code, db)
    except Exception:
        return {"ok": False, "msg": "短信发送失败，请稍后再试"}

    return {"ok": True, "msg": "验证码已发送"}


# ============ SMS 验证 ============
@router.post("/sms/verify")
async def sms_verify(request: Request, body: SmsVerifyRequest, db: AsyncSession = Depends(get_db)):
    phone = normalize_phone(body.phone)
    rate_limit(request, "sms-verify", phone, limit=10, window_seconds=600, block_seconds=900)
    now = datetime.now(timezone.utc)

    recent_failures = (await db.execute(
        select(sa_func.count()).select_from(SmsCode)
        .where(
            SmsCode.phone == phone,
            SmsCode.used == False,  # noqa: E712
            SmsCode.expires_at > now - timedelta(minutes=15),
        )
    )).scalar() or 0

    if recent_failures == 0:
        pass

    record = (await db.execute(
        select(SmsCode).where(
            SmsCode.phone == phone,
            SmsCode.code == body.code.strip(),
            SmsCode.used == False,  # noqa: E712
            SmsCode.expires_at > now,
        ).order_by(SmsCode.id.desc()).limit(1)
    )).scalar_one_or_none()

    if not record:
        return {"ok": False, "msg": "验证码错误或已过期"}

    await db.execute(update(SmsCode).where(SmsCode.id == record.id).values(used=True))

    user = (await db.execute(select(User).where(User.phone == phone))).scalar_one_or_none()
    if user:
        await db.execute(update(User).where(User.id == user.id).values(last_login=now))
    else:
        user = User(phone=phone, name=phone, total_orders=0, total_spent=0, last_login=now)
        db.add(user)
        await db.flush()
        ref_code = "FS" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        db.add(ReferralCode(user_id=user.id, code=ref_code))

    await db.commit()
    await db.refresh(user)

    token = create_token({"sub": str(user.id), "type": "user"}, expires_hours=168)
    return {"ok": True, "data": {"token": token, "user": _user_dict(user)}}


# ============ Email 发送 ============
@router.post("/email/send")
async def email_send(request: Request, body: EmailSendRequest, db: AsyncSession = Depends(get_db)):
    import re
    email = body.email.strip().lower()
    rate_limit(request, "email-send", email, limit=6, window_seconds=3600, block_seconds=900)
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return {"ok": False, "msg": "邮箱格式不正确"}

    now = datetime.now(timezone.utc)

    recent = (await db.execute(
        select(sa_func.count()).select_from(EmailCode)
        .where(EmailCode.email == email, EmailCode.created_at > now - timedelta(seconds=60))
    )).scalar() or 0
    if recent > 0:
        return {"ok": False, "msg": "请求过于频繁，请60秒后再试"}

    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    daily = (await db.execute(
        select(sa_func.count()).select_from(EmailCode)
        .where(EmailCode.email == email, EmailCode.created_at > today_start)
    )).scalar() or 0
    if daily >= 10:
        return {"ok": False, "msg": "今日验证码次数已达上限"}

    await db.execute(
        delete(EmailCode).where(
            EmailCode.email == email,
            (EmailCode.expires_at < now) | (EmailCode.used == True)  # noqa: E712
        )
    )

    is_dev = settings.ALLOW_DEV_LOGIN and email in DEV_EMAILS

    code = "000000" if is_dev else f"{random.randint(0, 999999):06d}"
    db.add(EmailCode(email=email, code=code, expires_at=now + timedelta(minutes=30 if is_dev else 5)))
    await db.commit()

    if not is_dev:
        try:
            await send_email_code(email, code, db)
        except Exception:
            return {"ok": False, "msg": "邮件发送失败，请稍后再试"}

    return {"ok": True, "msg": "验证码已发送到邮箱"}


# ============ Email 验证 ============
@router.post("/email/verify")
async def email_verify(request: Request, body: EmailVerifyRequest, db: AsyncSession = Depends(get_db)):
    email = body.email.strip().lower()
    rate_limit(request, "email-verify", email, limit=10, window_seconds=600, block_seconds=900)
    now = datetime.now(timezone.utc)

    is_dev = settings.ALLOW_DEV_LOGIN and email in DEV_EMAILS and body.code.strip() == "000000"

    record = None
    if not is_dev:
        record = (await db.execute(
            select(EmailCode).where(
                EmailCode.email == email,
                EmailCode.code == body.code.strip(),
                EmailCode.used == False,  # noqa: E712
                EmailCode.expires_at > now,
            ).order_by(EmailCode.id.desc()).limit(1)
        )).scalar_one_or_none()

        if not record:
            return {"ok": False, "msg": "验证码错误或已过期"}

    if record:
        await db.execute(update(EmailCode).where(EmailCode.id == record.id).values(used=True))

    email_phone = f"email_{email}"
    user = (await db.execute(
        select(User).where(or_(User.email == email, User.phone == email_phone)).order_by(User.id)
    )).scalars().first()
    if user:
        await db.execute(update(User).where(User.id == user.id).values(last_login=now))
    else:
        user = User(
            phone=email_phone, name=email.split("@")[0],
            email=email, total_orders=0, total_spent=0, last_login=now,
        )
        db.add(user)
        await db.flush()
        ref_code = "FS" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        db.add(ReferralCode(user_id=user.id, code=ref_code))

    await db.commit()
    await db.refresh(user)

    token = create_token({"sub": str(user.id), "type": "user"}, expires_hours=168)
    return {"ok": True, "data": {"token": token, "user": _user_dict(user)}}


# ============ 用户资料 ============
@router.get("/me")
async def get_profile(payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {"ok": True, "data": _user_dict(user)}


@router.put("/me")
async def update_profile(body: UserUpdateRequest, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in body.dict(exclude_unset=True).items() if v is not None}
    if updates:
        await db.execute(update(User).where(User.id == int(payload["sub"])).values(**updates))
        await db.commit()
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    return {"ok": True, "data": _user_dict(user)}


@router.get("/benefits")
async def my_benefits(payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
    user = (await db.execute(select(User).where(User.id == uid))).scalar_one_or_none()
    if not user:
        return {"ok": True, "data": {"coupons": [], "referral_code": None, "total_referrals": 0, "referral_rewards": 0, "compensation": 0}}
    identifiers = _user_coupon_identifiers(user)

    referral = (await db.execute(select(ReferralCode).where(ReferralCode.user_id == uid))).scalar_one_or_none()
    if not referral:
        for _ in range(8):
            code = "FS" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
            exists = (await db.execute(select(ReferralCode.id).where(ReferralCode.code == code))).scalar_one_or_none()
            if not exists:
                referral = ReferralCode(user_id=uid, code=code)
                db.add(referral)
                await db.flush()
                break

    referral_totals = (await db.execute(
        select(
            sa_func.count(ReferralRecord.id),
            sa_func.coalesce(sa_func.sum(ReferralRecord.reward_amount), 0),
        ).where(ReferralRecord.referrer_user_id == uid)
    )).one()

    owner_conditions = [Order.phone == user.phone]
    if user.email:
        owner_conditions.append(Order.email == user.email)
    used_rows = (await db.execute(
        select(Order.redeem_code, Order.order_no)
        .where(or_(*owner_conditions), Order.redeem_code.is_not(None), Order.redeem_code != "")
        .order_by(Order.id.desc())
    )).all()
    used_orders = {str(r.redeem_code): r.order_no for r in used_rows if r.redeem_code}
    used_codes = set(used_orders.keys())

    coupon_conditions = []
    if user.phone:
        coupon_conditions.append(RedeemCode.bound_phone == user.phone)
        coupon_conditions.append(RedeemCode.bound_customer == user.phone)
    if user.email:
        coupon_conditions.append(RedeemCode.bound_customer == user.email)
    if user.name:
        coupon_conditions.append(RedeemCode.bound_customer == user.name)
    coupons = []
    if coupon_conditions:
        coupon_rows = (await db.execute(
            select(RedeemCode)
            .where(or_(*coupon_conditions))
            .order_by(RedeemCode.is_active.desc(), RedeemCode.expires_at.is_(None).desc(), RedeemCode.expires_at.asc(), RedeemCode.id.desc())
            .limit(30)
        )).scalars().all()
        coupons = [
            coupon
            for coupon in (_coupon_dict(c, used_codes, used_orders) for c in coupon_rows)
            if coupon["status"] == "available"
        ]

    await db.commit()
    return {"ok": True, "data": {
        "referral_code": referral.code if referral else None,
        "total_referrals": int(referral_totals[0] or 0),
        "referral_rewards": float(referral_totals[1] or 0),
        "compensation": 0,
        "coupons": coupons,
    }}


@router.post("/coupons/claim")
async def claim_coupon(request: Request, body: dict, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
    user = (await db.execute(select(User).where(User.id == uid))).scalar_one_or_none()
    if not user:
        return {"ok": False, "msg": "用户不存在"}
    code = str(body.get("code") or "").strip().upper()
    rate_limit(request, "coupon-claim", code or str(uid), limit=12, window_seconds=600, block_seconds=900)
    if not code:
        return {"ok": False, "msg": "请输入兑换码"}

    coupon = (await db.execute(
        select(RedeemCode).where(RedeemCode.code == code, RedeemCode.is_active == 1)
    )).scalar_one_or_none()
    if not coupon:
        return {"ok": False, "msg": "兑换码不存在"}
    if coupon.expires_at and coupon.expires_at < datetime.now():
        return {"ok": False, "msg": "兑换码已过期"}
    if int(coupon.used_count or 0) >= int(coupon.max_use or 1):
        return {"ok": False, "msg": "兑换码已使用"}

    identifiers = _user_coupon_identifiers(user)
    bound_values = {
        str(coupon.bound_phone or "").strip(),
        str(coupon.bound_customer or "").strip().lower(),
    }
    bound_values = {v for v in bound_values if v}
    if bound_values and identifiers.isdisjoint(bound_values):
        return {"ok": False, "msg": "这个兑换码已绑定其他客户"}

    updates = {}
    if user.phone and not str(user.phone).startswith(("email_", "google_", "apple_")):
        updates["bound_phone"] = user.phone
    if user.email:
        updates["bound_customer"] = user.email.lower()
    elif user.phone:
        updates["bound_customer"] = user.phone
    elif user.name:
        updates["bound_customer"] = user.name

    if updates:
        await db.execute(update(RedeemCode).where(RedeemCode.id == coupon.id).values(**updates))
        await db.commit()
        coupon = (await db.execute(select(RedeemCode).where(RedeemCode.id == coupon.id))).scalar_one()
    return {"ok": True, "msg": "已领取到我的券包", "data": _coupon_dict(coupon, set(), {})}


# ============ 用户订单 ============
@router.get("/orders")
async def my_orders(payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    if not user:
        return {"ok": True, "data": []}
    owner_conditions = [Order.phone == user.phone]
    if user.email:
        owner_conditions.append(Order.email == user.email)
    rows = (await db.execute(
        select(Order)
        .where(or_(*owner_conditions), Order.parent_order_id.is_(None), Order.source != "demo")
        .order_by(Order.id.desc())
        .limit(50)
    )).scalars().all()
    data = []
    for order in rows:
        progress = await sync_order_progress(order, db)
        item = {
            "order_no": order.order_no,
            "plan_name": order.plan_name,
            "cycle_name": order.cycle_name,
            "cycle_start": order.cycle_start,
            "cycle_end": order.cycle_end,
            "amount": order.amount,
            "pay_status": order.pay_status,
            "pay_method": order.pay_method,
            "status": order.status,
            "suburb": order.suburb,
            "address": order.address,
            "pause_from": order.pause_from,
            "pause_to": order.pause_to,
            "created_at": order.created_at,
            "progress": progress,
        }
        upcoming_days = (await db.execute(
            select(DeliveryDay.delivery_date, DeliveryDay.status, DeliveryDay.suburb, DeliveryDay.address)
            .where(DeliveryDay.order_id == order.id)
            .order_by(DeliveryDay.delivery_date)
            .limit(25)
        )).all()
        item["delivery_days"] = [dict(r._mapping) for r in upcoming_days]
        data.append(item)
    await db.commit()
    return {"ok": True, "data": data}


@router.get("/monthly-card")
async def monthly_card(payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    if not user:
        return {"ok": True, "data": None}
    owner_conditions = [Order.phone == user.phone]
    if user.email:
        owner_conditions.append(Order.email == user.email)
    order = (await db.execute(
        select(Order)
        .where(
            or_(*owner_conditions),
            Order.source != "demo",
            Order.plan_code == "monthly",
            Order.parent_order_id.is_(None),
            Order.status.in_(["active", "confirmed", "submitted", "exception"]),
        )
        .order_by(Order.id.desc())
        .limit(1)
    )).scalar_one_or_none()
    if not order:
        return {"ok": True, "data": None}
    progress = await sync_order_progress(order, db)
    days = (await db.execute(
        select(DeliveryDay.delivery_date, DeliveryDay.status, DeliveryDay.pause_reason, DeliveryDay.exception_reason)
        .where(DeliveryDay.order_id == order.id)
        .order_by(DeliveryDay.delivery_date)
    )).all()
    await db.commit()
    return {"ok": True, "data": {
        "order_no": order.order_no,
        "plan_name": order.plan_name,
        "status": order.status,
        "cycle_start": order.cycle_start,
        "cycle_end": order.cycle_end,
        "pause_from": order.pause_from,
        "pause_to": order.pause_to,
        "progress": progress,
        "delivery_days": [dict(r._mapping) for r in days],
    }}


# ============ 地址管理 ============
def _addr_dict(a: UserAddress) -> dict:
    return {
        "id": a.id, "label": a.label, "suburb": a.suburb,
        "contact_name": a.contact_name,
        "contact_phone": a.contact_phone,
        "contact_wechat": a.contact_wechat,
        "address": a.address, "unit_number": a.unit_number,
        "street_address": a.street_address, "postcode": a.postcode,
        "state": a.state, "country": a.country,
        "delivery_note": a.delivery_note,
        "placement_image": a.placement_image,
        "is_default": a.is_default,
    }


def _address_required_error(body: dict) -> Optional[str]:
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


async def _sync_user_contact_from_address(db: AsyncSession, uid: int, body: dict) -> None:
    user = (await db.execute(select(User).where(User.id == uid))).scalar_one_or_none()
    if not user:
        return
    phone = normalize_phone(str(body.get("contact_phone") or ""))
    updates = {
        "name": str(body.get("contact_name") or user.name).strip() or user.name,
        "wechat": str(body.get("contact_wechat") or user.wechat or "").strip() or user.wechat,
        "suburb": str(body.get("suburb") or user.suburb or "").strip() or user.suburb,
        "address": str(body.get("address") or user.address or "").strip() or user.address,
    }
    if phone and is_valid_phone(phone) and str(user.phone or "").startswith("email_"):
        phone_owner = (await db.execute(
            select(User.id).where(User.phone == phone, User.id != uid)
        )).scalar_one_or_none()
        if not phone_owner:
            updates["phone"] = phone
    await db.execute(update(User).where(User.id == uid).values(**updates))


@router.get("/addresses")
async def list_addresses(payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
    rows = (await db.execute(
        select(UserAddress).where(UserAddress.user_id == uid)
        .order_by(UserAddress.is_default.desc(), UserAddress.created_at.desc())
    )).scalars().all()
    return {"ok": True, "data": [_addr_dict(a) for a in rows]}


@router.post("/addresses")
async def create_address(body: dict, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
    required_error = _address_required_error(body)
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
        suburb=body["suburb"],
        address=body["address"],
        unit_number=body.get("unit_number"),
        street_address=body.get("street_address"),
        postcode=body.get("postcode"),
        state=body.get("state"),
        country=body.get("country"),
        delivery_note=body.get("delivery_note"),
        placement_image=body.get("placement_image"),
        is_default=make_default,
    )
    db.add(addr)
    if make_default:
        await _sync_user_contact_from_address(db, uid, body)
    await db.commit()
    await db.refresh(addr)
    return {"ok": True, "data": _addr_dict(addr)}


@router.put("/addresses/{addr_id}")
async def update_address(addr_id: int, body: dict, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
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
        required_error = _address_required_error(merged)
        if required_error:
            return {"ok": False, "msg": required_error}
    if "contact_phone" in body:
        body["contact_phone"] = normalize_phone(str(body.get("contact_phone") or ""))
    for k in (
        "label", "contact_name", "contact_phone", "contact_wechat",
        "suburb", "address", "unit_number", "street_address",
        "postcode", "state", "country", "delivery_note", "placement_image",
    ):
        if k in body:
            setattr(addr, k, body[k])
    if addr.is_default or body.get("is_default"):
        await _sync_user_contact_from_address(db, uid, {
            "contact_name": addr.contact_name,
            "contact_phone": addr.contact_phone,
            "contact_wechat": addr.contact_wechat,
            "suburb": addr.suburb,
            "address": addr.address,
        })
    await db.commit()
    return {"ok": True}


@router.delete("/addresses/{addr_id}")
async def delete_address(addr_id: int, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
    result = await db.execute(
        delete(UserAddress).where(UserAddress.id == addr_id, UserAddress.user_id == uid)
    )
    await db.commit()
    if result.rowcount == 0:
        return {"ok": False, "msg": "地址不存在"}
    return {"ok": True}


@router.patch("/addresses/{addr_id}/default")
async def set_default_address(addr_id: int, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    uid = int(payload["sub"])
    await db.execute(update(UserAddress).where(UserAddress.user_id == uid).values(is_default=False))
    result = await db.execute(
        update(UserAddress).where(UserAddress.id == addr_id, UserAddress.user_id == uid).values(is_default=True)
    )
    await db.commit()
    if result.rowcount == 0:
        return {"ok": False, "msg": "地址不存在"}
    return {"ok": True}


# ============ 订单暂停 ============
@router.post("/orders/{order_no}/pause")
async def pause_order(order_no: str, body: dict, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    if not user:
        return {"ok": False, "msg": "用户不存在"}
    order = (await db.execute(
        select(Order).where(Order.order_no == order_no, Order.phone == user.phone)
    )).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.status not in ("submitted", "confirmed"):
        return {"ok": False, "msg": "该订单无法暂停"}
    pause_from = body.get("pause_from", "")
    pause_to = body.get("pause_to", "")
    if not pause_from or not pause_to:
        return {"ok": False, "msg": "请选择暂停日期范围"}
    await apply_pause(order, db, pause_from, pause_to, reason=body.get("reason"))
    await db.commit()
    return {"ok": True}


@router.delete("/orders/{order_no}/pause")
async def cancel_pause(order_no: str, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    if not user:
        return {"ok": False, "msg": "用户不存在"}
    order = (await db.execute(
        select(Order).where(Order.order_no == order_no, Order.phone == user.phone)
    )).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    await cancel_order_pause(order, db)
    await db.commit()
    return {"ok": True}


# ============ 修改订单地址 ============
@router.patch("/orders/{order_no}/address")
async def change_order_address(order_no: str, body: dict, payload: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == int(payload["sub"])))).scalar_one_or_none()
    if not user:
        return {"ok": False, "msg": "用户不存在"}
    order = (await db.execute(
        select(Order).where(Order.order_no == order_no, Order.phone == user.phone)
    )).scalar_one_or_none()
    if not order:
        return {"ok": False, "msg": "订单不存在"}
    if order.status not in ("submitted", "confirmed"):
        return {"ok": False, "msg": "该订单地址无法修改"}
    updates = {}
    if "suburb" in body:
        updates["suburb"] = body["suburb"]
    if "address" in body:
        updates["address"] = body["address"]
    if not updates:
        return {"ok": False, "msg": "请提供新地址"}
    scope = body.get("scope", "future")
    delivery_date = body.get("delivery_date")
    q = update(DeliveryDay).where(DeliveryDay.order_id == order.id, DeliveryDay.status == "scheduled")
    if scope == "single" and delivery_date:
        q = q.where(DeliveryDay.delivery_date == delivery_date)
    elif delivery_date:
        await db.execute(update(Order).where(Order.id == order.id).values(**updates))
        q = q.where(DeliveryDay.delivery_date >= delivery_date)
    else:
        await db.execute(update(Order).where(Order.id == order.id).values(**updates))
    await db.execute(q.values(**updates))
    await db.commit()
    return {"ok": True}


# ============ Google Sign-In (Phase 2) ============
@router.post("/google")
async def google_login(body: GoogleLoginRequest, db: AsyncSession = Depends(get_db)):
    from ..config import settings as cfg
    if not cfg.GOOGLE_CLIENT_ID:
        return {"ok": False, "msg": "Google 登录未配置"}

    try:
        from google.oauth2 import id_token as google_id_token
        from google.auth.transport import requests as google_requests
        import asyncio

        loop = asyncio.get_running_loop()
        idinfo = await loop.run_in_executor(
            None,
            lambda: google_id_token.verify_oauth2_token(
                body.id_token, google_requests.Request(), cfg.GOOGLE_CLIENT_ID
            ),
        )
    except ValueError:
        return {"ok": False, "msg": "Google 登录验证失败"}
    except Exception:
        return {"ok": False, "msg": "Google 登录暂时不可用，请稍后再试"}

    sub = idinfo.get("sub", "")
    email = idinfo.get("email", "")
    name = idinfo.get("name", "")
    picture = idinfo.get("picture", "")
    now = datetime.now(timezone.utc)

    user = (await db.execute(select(User).where(User.google_sub == sub))).scalar_one_or_none()
    if not user and email:
        user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
        if user:
            await db.execute(update(User).where(User.id == user.id).values(google_sub=sub))

    if user:
        updates = {"last_login": now}
        if name and not user.name:
            updates["name"] = name
        if picture:
            updates["avatar_url"] = picture
        if email and not user.email:
            updates["email"] = email
        await db.execute(update(User).where(User.id == user.id).values(**updates))
    else:
        user = User(
            phone=f"google_{sub}", name=name or "Google User",
            email=email, avatar_url=picture, google_sub=sub,
            last_login=now, total_orders=0, total_spent=0,
        )
        db.add(user)
        await db.flush()

    await db.commit()
    await db.refresh(user)

    token = create_token({"sub": str(user.id), "type": "user"}, expires_hours=168)
    return {"ok": True, "data": {"token": token, "user": _user_dict(user)}}


# ============ Apple Sign In (Phase 3) ============
@router.post("/apple")
async def apple_login(body: AppleLoginRequest, db: AsyncSession = Depends(get_db)):
    from ..config import settings as cfg
    if not cfg.APPLE_SERVICE_ID:
        return {"ok": False, "msg": "Apple 登录未配置"}

    try:
        import jwt as pyjwt
        import asyncio
        import requests as req_lib

        loop = asyncio.get_running_loop()
        jwks_resp = await loop.run_in_executor(
            None, lambda: req_lib.get("https://appleid.apple.com/auth/keys", timeout=5)
        )
        jwks = jwks_resp.json()

        header = pyjwt.get_unverified_header(body.id_token)
        kid = header.get("kid")

        key_data = None
        for k in jwks.get("keys", []):
            if k.get("kid") == kid:
                key_data = k
                break
        if not key_data:
            return {"ok": False, "msg": "Apple 登录验证失败"}

        from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicNumbers
        from cryptography.hazmat.backends import default_backend
        import base64

        def _b64_to_int(val: str) -> int:
            val += "=" * (4 - len(val) % 4)
            return int.from_bytes(base64.urlsafe_b64decode(val), "big")

        public_numbers = RSAPublicNumbers(
            e=_b64_to_int(key_data["e"]),
            n=_b64_to_int(key_data["n"]),
        )
        public_key = public_numbers.public_key(default_backend())

        decoded = pyjwt.decode(
            body.id_token,
            public_key,
            algorithms=["RS256"],
            audience=cfg.APPLE_SERVICE_ID,
            issuer="https://appleid.apple.com",
        )
    except Exception:
        return {"ok": False, "msg": "Apple 登录验证失败"}

    sub = decoded.get("sub", "")
    email = decoded.get("email", "")
    is_private_relay = "privaterelay" in email if email else False
    now = datetime.now(timezone.utc)

    user = (await db.execute(select(User).where(User.apple_sub == sub))).scalar_one_or_none()
    if not user and email and not is_private_relay:
        user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
        if user:
            await db.execute(update(User).where(User.id == user.id).values(apple_sub=sub))

    if user:
        updates = {"last_login": now}
        if email and not user.email:
            updates["email"] = email
        await db.execute(update(User).where(User.id == user.id).values(**updates))
    else:
        user = User(
            phone=f"apple_{sub}", name="Apple User",
            email=email or None, apple_sub=sub,
            last_login=now, total_orders=0, total_spent=0,
        )
        db.add(user)
        await db.flush()

    await db.commit()
    await db.refresh(user)

    token = create_token({"sub": str(user.id), "type": "user"}, expires_hours=168)
    return {"ok": True, "data": {"token": token, "user": _user_dict(user)}}
