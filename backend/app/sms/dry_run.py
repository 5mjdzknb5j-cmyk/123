import logging

from ..config import settings
from .base import SmsProvider

logger = logging.getLogger(__name__)


class DryRunProvider(SmsProvider):
    def __init__(self, **kwargs):
        super().__init__(credentials={}, **kwargs)

    async def send_code(self, phone: str, code: str) -> bool:
        if settings.is_production:
            raise RuntimeError("生产环境不能使用 DryRun SMS")
        logger.warning("[DryRun SMS] phone=%s code=%s", phone, code)
        print(f"[DryRun SMS] phone={phone} code={code}")
        return True
