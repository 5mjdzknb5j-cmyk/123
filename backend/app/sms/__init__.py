import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import SmsProvider
from .crypto import decrypt_credentials

logger = logging.getLogger(__name__)


def _build_provider(provider: str, credentials: dict, sign_name: str, template_id: str) -> SmsProvider:
    if provider == "twilio":
        from .twilio_provider import TwilioProvider
        return TwilioProvider(credentials=credentials, sign_name=sign_name, template_id=template_id)
    elif provider == "aliyun":
        from .aliyun_provider import AliyunProvider
        return AliyunProvider(credentials=credentials, sign_name=sign_name, template_id=template_id)
    elif provider == "tencent":
        from .tencent_provider import TencentProvider
        return TencentProvider(credentials=credentials, sign_name=sign_name, template_id=template_id)
    else:
        from .dry_run import DryRunProvider
        return DryRunProvider()


async def get_sms_provider(db: AsyncSession) -> SmsProvider:
    from ..models import SmsConfig

    row = (await db.execute(
        select(SmsConfig).where(SmsConfig.is_active == 1)
    )).scalar_one_or_none()

    if row and row.credentials:
        try:
            creds = decrypt_credentials(row.credentials)
        except Exception:
            logger.error("Failed to decrypt SMS credentials for provider=%s, falling back to DryRun", row.provider)
            from .dry_run import DryRunProvider
            return DryRunProvider()
        return _build_provider(row.provider, creds, row.sign_name or "", row.template_id or "")

    logger.info("No active SMS config in DB, using DryRunProvider")
    from .dry_run import DryRunProvider
    return DryRunProvider()


async def send_sms(phone: str, code: str, db: AsyncSession) -> bool:
    provider = await get_sms_provider(db)
    return await provider.send_code(phone, code)
