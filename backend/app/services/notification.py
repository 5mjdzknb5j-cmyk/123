import logging
import asyncio
import smtplib
from html import escape
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models import User, SmsConfig
from ..sms import send_sms
from ..sms.crypto import decrypt_credentials

logger = logging.getLogger(__name__)

STATUS_LABELS = {
    "submitted": "待确认",
    "confirmed": "已确认",
    "active": "生效中",
    "delivering": "配送中",
    "completed": "已完成",
    "cancelled": "已取消",
    "exception": "异常待处理",
}


def _amount_str(amount) -> str:
    if isinstance(amount, Decimal):
        return f"{float(amount):.2f}"
    return f"{float(amount):.2f}"


def _h(value) -> str:
    return escape(str(value or ""), quote=True)


def _subject_text(value) -> str:
    return str(value or "").replace("\r", " ").replace("\n", " ")[:160]


async def _get_email_creds(db: AsyncSession) -> dict:
    row = (await db.execute(
        select(SmsConfig).where(SmsConfig.provider == "email", SmsConfig.is_active == 1)
    )).scalar_one_or_none()
    if row and row.credentials:
        try:
            return decrypt_credentials(row.credentials)
        except Exception:
            pass
    return {}


async def _send_email(to: str, subject: str, html: str, db: AsyncSession):
    creds = await _get_email_creds(db)
    if not creds or not creds.get("smtp_host"):
        logger.info("[DryRun Notify Email] notification email is not configured")
        return

    smtp_host = creds.get("smtp_host", "")
    smtp_port = int(creds.get("smtp_port", 465))
    smtp_user = creds.get("smtp_user", "")
    smtp_pass = creds.get("smtp_pass", "")
    from_addr = creds.get("from_addr", smtp_user)
    use_ssl = creds.get("use_ssl", True)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"饭师傅 <{from_addr}>"
    msg["To"] = to
    msg.attach(MIMEText(html, "html", "utf-8"))

    loop = asyncio.get_running_loop()

    def _do_send():
        if use_ssl:
            server = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10)
        else:
            server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
            server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(from_addr, to, msg.as_string())
        server.quit()

    await loop.run_in_executor(None, _do_send)


async def notify_order_created(order, db: AsyncSession):
    """Send confirmation to user + alert to admin after order created."""
    try:
        phone = order.phone
        amount = _amount_str(order.amount)

        sms_text = f"饭师傅订单确认 订单号:{order.order_no} 套餐:{order.plan_name} 金额:${amount} 配送:{order.cycle_start}~{order.cycle_end}"
        if phone and not phone.startswith(("google_", "apple_", "email_")):
            try:
                await send_sms(phone, sms_text, db)
            except Exception as e:
                logger.error("Order confirm SMS failed: %s", e)

        user = (await db.execute(select(User).where(User.phone == phone))).scalar_one_or_none()
        user_email = user.email if user else None
        if user_email:
            html = f"""
            <div style="font-family:sans-serif;max-width:520px;margin:0 auto;padding:32px;">
              <h2 style="color:#1a1a2e;">饭师傅 · 订单确认</h2>
              <p>感谢您的订购！以下是订单详情：</p>
              <table style="width:100%;border-collapse:collapse;margin:16px 0;">
                <tr><td style="padding:8px;border-bottom:1px solid #eee;color:#666;">订单号</td>
                    <td style="padding:8px;border-bottom:1px solid #eee;font-weight:600;">{_h(order.order_no)}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;color:#666;">套餐</td>
                    <td style="padding:8px;border-bottom:1px solid #eee;">{_h(order.plan_name)}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;color:#666;">金额</td>
                    <td style="padding:8px;border-bottom:1px solid #eee;font-weight:600;">${_h(amount)}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;color:#666;">配送周期</td>
                    <td style="padding:8px;border-bottom:1px solid #eee;">{_h(order.cycle_start)} ~ {_h(order.cycle_end)}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;color:#666;">配送地址</td>
                    <td style="padding:8px;border-bottom:1px solid #eee;">{_h(order.suburb)}, {_h(order.address)}</td></tr>
              </table>
              <p style="color:#666;font-size:14px;">如有问题请联系我们。</p>
            </div>
            """
            try:
                await _send_email(user_email, f"饭师傅 · 订单确认 {_subject_text(order.order_no)}", html, db)
            except Exception as e:
                logger.error("Order confirm email failed: %s", e)

        if settings.ADMIN_NOTIFY_EMAIL:
            admin_html = f"""
            <div style="font-family:sans-serif;max-width:520px;margin:0 auto;padding:32px;">
              <h2 style="color:#1a1a2e;">新订单提醒</h2>
              <p>收到一笔新订单：</p>
              <ul style="line-height:1.8;">
                <li><b>订单号：</b>{_h(order.order_no)}</li>
                <li><b>客户：</b>{_h(order.customer_name)}（{_h(order.phone)}）</li>
                <li><b>套餐：</b>{_h(order.plan_name)}</li>
                <li><b>金额：</b>${_h(amount)}</li>
                <li><b>区域：</b>{_h(order.suburb)}</li>
              </ul>
            </div>
            """
            try:
                await _send_email(
                    settings.ADMIN_NOTIFY_EMAIL,
                    f"新订单 {_subject_text(order.order_no)} - {_subject_text(order.customer_name)}",
                    admin_html,
                    db,
                )
            except Exception as e:
                logger.error("Admin notify email failed: %s", e)

    except Exception as e:
        logger.error("notify_order_created error: %s", e)


async def notify_order_status_changed(order, new_status: str, db: AsyncSession):
    """Send status update notification to user."""
    if new_status not in STATUS_LABELS:
        return

    try:
        label = STATUS_LABELS[new_status]
        phone = order.phone

        sms_text = f"饭师傅订单{label} 订单号:{order.order_no}"
        if new_status == "delivering":
            sms_text += " 今日配送中，请留意接收"
        elif new_status == "completed":
            sms_text += " 已配送完成，感谢惠顾"

        if phone and not phone.startswith(("google_", "apple_", "email_")):
            try:
                await send_sms(phone, sms_text, db)
            except Exception as e:
                logger.error("Status notify SMS failed: %s", e)

        user = (await db.execute(select(User).where(User.phone == phone))).scalar_one_or_none()
        user_email = user.email if user else None
        if user_email:
            html = f"""
            <div style="font-family:sans-serif;max-width:520px;margin:0 auto;padding:32px;">
              <h2 style="color:#1a1a2e;">饭师傅 · 订单状态更新</h2>
              <p>您的订单 <b>{_h(order.order_no)}</b> 状态已更新为：</p>
              <div style="font-size:20px;font-weight:700;color:#4361ee;background:#f0f4ff;
                          padding:12px 24px;border-radius:8px;text-align:center;margin:16px 0;">
                {_h(label)}
              </div>
              <p style="color:#666;font-size:14px;">如有问题请联系我们。</p>
            </div>
            """
            try:
                await _send_email(user_email, f"饭师傅 · 订单{_subject_text(label)} {_subject_text(order.order_no)}", html, db)
            except Exception as e:
                logger.error("Status notify email failed: %s", e)

    except Exception as e:
        logger.error("notify_order_status_changed error: %s", e)
