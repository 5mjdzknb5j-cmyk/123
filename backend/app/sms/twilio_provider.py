import asyncio

from .base import SmsProvider


class TwilioProvider(SmsProvider):
    async def send_code(self, phone: str, code: str) -> bool:
        from twilio.rest import Client

        sid = self.credentials.get("account_sid", "")
        token = self.credentials.get("auth_token", "")
        from_number = self.credentials.get("phone_from", "")

        client = Client(sid, token)
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            None,
            lambda: client.messages.create(
                body=f"【饭师傅】您的验证码是 {code}，5分钟内有效。",
                from_=from_number,
                to=phone,
            ),
        )
        return True
