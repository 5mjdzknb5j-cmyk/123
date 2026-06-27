import re
from typing import Optional

from pydantic import BaseModel, field_validator


class RedeemValidateRequest(BaseModel):
    code: str
    plan_code: Optional[str] = None
    amount: Optional[float] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    customer_name: Optional[str] = None


class OrderCreateRequest(BaseModel):
    plan_code: str
    cycle_id: int
    customer_name: str
    phone: str
    wechat: Optional[str] = None
    suburb: str
    address: str
    delivery_note: str
    placement_image: Optional[str] = None
    email: str = ""
    unit_number: Optional[str] = None
    street_address: Optional[str] = None
    postcode: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    drink_choice: str = "water"
    pay_method: str
    redeem_code: Optional[str] = None
    referral_code: Optional[str] = None

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        cleaned = re.sub(r'[\s\-]', '', v)
        pattern = r'^(\+?61|0)?4\d{8}$|^1[3-9]\d{9}$|^\+?86\d{11}$'
        if not re.match(pattern, cleaned):
            raise ValueError('请输入有效的手机号（支持澳洲04xx或中国手机号）')
        return v

    @field_validator(
        'customer_name', 'wechat', 'suburb', 'address', 'delivery_note',
        'placement_image', 'email', 'unit_number', 'street_address',
        'postcode', 'state', 'country', 'drink_choice', 'redeem_code',
        'referral_code',
    )
    @classmethod
    def validate_text_length(cls, v, info):
        if v is None:
            return v
        text = str(v).strip()
        limits = {
            'customer_name': 80,
            'wechat': 80,
            'suburb': 80,
            'address': 300,
            'delivery_note': 500,
            'placement_image': 500,
            'email': 180,
            'unit_number': 60,
            'street_address': 180,
            'postcode': 12,
            'state': 32,
            'country': 60,
            'drink_choice': 32,
            'redeem_code': 80,
            'referral_code': 80,
        }
        max_length = limits.get(info.field_name, 300)
        if len(text) > max_length:
            raise ValueError(f'{info.field_name} 超过长度限制')
        return text
