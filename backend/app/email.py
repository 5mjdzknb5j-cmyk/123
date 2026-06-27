import logging
import asyncio
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .sms.crypto import decrypt_credentials

logger = logging.getLogger(__name__)


async def send_email_code(to_email: str, code: str, db: AsyncSession) -> bool:
    from .models import SmsConfig

    row = (await db.execute(
        select(SmsConfig).where(SmsConfig.provider == "email", SmsConfig.is_active == 1)
    )).scalar_one_or_none()

    if row and row.credentials:
        try:
            creds = decrypt_credentials(row.credentials)
        except Exception:
            logger.error("Failed to decrypt email credentials, using DryRun")
            creds = None
    else:
        creds = None

    if not creds or not creds.get("smtp_host"):
        if settings.is_production:
            raise RuntimeError("生产环境邮件验证码服务未配置")
        logger.warning("[DryRun Email] to=%s code=%s", to_email, code)
        print(f"[DryRun Email] to={to_email} code={code}")
        return True

    smtp_host = creds.get("smtp_host", "")
    smtp_port = int(creds.get("smtp_port", 465))
    smtp_user = creds.get("smtp_user", "")
    smtp_pass = creds.get("smtp_pass", "")
    from_addr = creds.get("from_addr", smtp_user)
    use_ssl = creds.get("use_ssl", True)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"饭师傅 · 验证码 {code}"
    msg["From"] = f"饭师傅 <{from_addr}>"
    msg["To"] = to_email

    html = f"""
    <div style="font-family:sans-serif;max-width:480px;margin:0 auto;padding:32px;">
      <h2 style="color:#1a1a2e;">饭师傅 · 小饭桌</h2>
      <p>您好，您的验证码是：</p>
      <div style="font-size:32px;font-weight:700;letter-spacing:8px;color:#4361ee;
                  background:#f0f4ff;padding:16px 24px;border-radius:8px;text-align:center;
                  margin:20px 0;">{code}</div>
      <p style="color:#666;font-size:14px;">验证码 5 分钟内有效，请勿分享给他人。</p>
    </div>
    """
    msg.attach(MIMEText(html, "html", "utf-8"))

    loop = asyncio.get_running_loop()

    def _send():
        if use_ssl:
            server = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10)
        else:
            server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
            server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(from_addr, to_email, msg.as_string())
        server.quit()

    await loop.run_in_executor(None, _send)
    return True
