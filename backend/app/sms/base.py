from abc import ABC, abstractmethod


class SmsProvider(ABC):
    def __init__(self, credentials: dict, sign_name: str = "", template_id: str = ""):
        self.credentials = credentials
        self.sign_name = sign_name
        self.template_id = template_id

    @abstractmethod
    async def send_code(self, phone: str, code: str) -> bool:
        ...
