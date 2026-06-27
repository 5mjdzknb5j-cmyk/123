import json
import asyncio

from .base import SmsProvider


class AliyunProvider(SmsProvider):
    async def send_code(self, phone: str, code: str) -> bool:
        from alibabacloud_dysmsapi20170525.client import Client
        from alibabacloud_dysmsapi20170525.models import SendSmsRequest
        from alibabacloud_tea_openapi.models import Config

        config = Config(
            access_key_id=self.credentials.get("access_key_id", ""),
            access_key_secret=self.credentials.get("access_key_secret", ""),
        )
        config.endpoint = "dysmsapi.aliyuncs.com"
        client = Client(config)

        request = SendSmsRequest(
            phone_numbers=phone,
            sign_name=self.sign_name,
            template_code=self.template_id,
            template_param=json.dumps({"code": code}),
        )

        loop = asyncio.get_running_loop()
        resp = await loop.run_in_executor(None, client.send_sms, request)
        if resp.body.code != "OK":
            raise RuntimeError(f"Aliyun SMS error: {resp.body.code} - {resp.body.message}")
        return True
