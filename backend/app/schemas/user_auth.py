import re
from typing import Optional

from pydantic import BaseModel, field_validator


PHONE_RE = re.compile(r"^(\+?61|0)?4\d{8}$|^1[3-9]\d{9}$|^\+?86\d{11}$")
EMAIL_RE = re.compile(r"^[^@\s]{1,100}@[^@\s]{1,80}\.[^@\s]{2,20}$")


def _clean(value: Optional[str], max_len: int) -> Optional[str]:
    if value is None:
        return value
    cleaned = str(value).strip()
    if len(cleaned) > max_len:
        raise ValueError(f"长度不能超过 {max_len} 个字符")
    return cleaned


def _clean_phone(value: str) -> str:
    cleaned = str(value).strip().replace(" ", "")
    if not PHONE_RE.match(cleaned):
        raise ValueError("手机号格式不正确")
    return cleaned


def _clean_email(value: str) -> str:
    cleaned = str(value).strip().lower()
    if len(cleaned) > 180 or not EMAIL_RE.match(cleaned):
        raise ValueError("邮箱格式不正确")
    return cleaned


def _clean_code(value: str) -> str:
    cleaned = str(value).strip()
    if not re.fullmatch(r"\d{6}", cleaned):
        raise ValueError("验证码格式不正确")
    return cleaned


class SmsSendRequest(BaseModel):
    phone: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return _clean_phone(value)


class SmsVerifyRequest(BaseModel):
    phone: str
    code: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return _clean_phone(value)

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        return _clean_code(value)


class EmailSendRequest(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return _clean_email(value)


class EmailVerifyRequest(BaseModel):
    email: str
    code: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return _clean_email(value)

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        return _clean_code(value)


class GoogleLoginRequest(BaseModel):
    id_token: str


class AppleLoginRequest(BaseModel):
    id_token: str
    authorization_code: Optional[str] = None


class UserProfileResponse(BaseModel):
    id: int
    phone: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    avatar_url: Optional[str] = None
    suburb: Optional[str] = None
    address: Optional[str] = None
    default_note: Optional[str] = None
    total_orders: Optional[int] = 0
    total_spent: Optional[float] = 0


class UserUpdateRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    wechat: Optional[str] = None
    phone: Optional[str] = None
    suburb: Optional[str] = None
    address: Optional[str] = None
    default_note: Optional[str] = None
    default_placement_image: Optional[str] = None

    @field_validator("name", "wechat", mode="before")
    @classmethod
    def validate_short_text(cls, value: Optional[str]) -> Optional[str]:
        return _clean(value, 80)

    @field_validator("suburb", mode="before")
    @classmethod
    def validate_suburb(cls, value: Optional[str]) -> Optional[str]:
        return _clean(value, 80)

    @field_validator("address", mode="before")
    @classmethod
    def validate_address(cls, value: Optional[str]) -> Optional[str]:
        return _clean(value, 300)

    @field_validator("default_note", mode="before")
    @classmethod
    def validate_note(cls, value: Optional[str]) -> Optional[str]:
        return _clean(value, 500)

    @field_validator("default_placement_image", mode="before")
    @classmethod
    def validate_image_url(cls, value: Optional[str]) -> Optional[str]:
        return _clean(value, 500)

    @field_validator("phone", mode="before")
    @classmethod
    def validate_optional_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is None or str(value).strip() == "":
            return value
        return _clean_phone(str(value))

    @field_validator("email", mode="before")
    @classmethod
    def validate_optional_email(cls, value: Optional[str]) -> Optional[str]:
        if value is None or str(value).strip() == "":
            return value
        return _clean_email(str(value))
