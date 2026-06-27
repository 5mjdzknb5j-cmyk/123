from typing import Optional

from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginData(BaseModel):
    token: str
    role: str
    username: str


class LoginResponse(BaseModel):
    ok: bool
    data: Optional[LoginData] = None
    msg: Optional[str] = None
