import base64
import hashlib
import json

from cryptography.fernet import Fernet

from ..config import settings


def _derive_key() -> bytes:
    digest = hashlib.sha256(settings.JWT_SECRET.encode()).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_credentials(data: dict) -> str:
    f = Fernet(_derive_key())
    return f.encrypt(json.dumps(data).encode()).decode()


def decrypt_credentials(token: str) -> dict:
    f = Fernet(_derive_key())
    return json.loads(f.decrypt(token.encode()).decode())
