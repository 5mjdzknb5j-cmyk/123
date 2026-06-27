import asyncio

from .base import SmsProvider


class TencentProvider(SmsProvider):
    async def send_code(self, phone: str, code: str) -> bool:
        from tencentcloud.common import credential
        from tencentcloud.sms.v20210111 import sms_client, models

        cred = credential.Credential(
            self.credentials.get("secret_id", ""),
            self.credentials.get("secret_key", ""),
        )
        client = sms_client.SmsClient(cred, "ap-guangzhou")

        req = models.SendSmsRequest()
        req.SmsSdkAppId = self.credentials.get("app_id", "")
        req.SignName = self.sign_name
        req.TemplateId = self.template_id
        req.TemplateParamSet = [code]
        req.PhoneNumberSet = [phone]

        loop = asyncio.get_running_loop()
        resp = await loop.run_in_executor(None, client.SendSms, req)

        status = resp.SendStatusSet[0]
        if status.Code != "Ok":
            raise RuntimeError(f"Tencent SMS error: {status.Code} - {status.Message}")
        return True
