import uuid
import imghdr
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Request, status
from fastapi.security import HTTPAuthorizationCredentials
from jose import JWTError

from ..auth import bearer_scheme, decode_token
from ..security import rate_limit

router = APIRouter(prefix="/api")

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_KINDS = {"jpeg": ".jpg", "png": ".png", "webp": ".webp"}
MAX_SIZE = 5 * 1024 * 1024  # 5 MB


def _detect_image_kind(content: bytes) -> Optional[str]:
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp"
    return imghdr.what(None, content)


async def _require_upload_actor(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="请先登录后再上传图片")
    try:
        payload = decode_token(credentials.credentials)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已过期，请重新登录")
    if payload.get("type") == "user":
        return payload
    if payload.get("type") == "admin" and payload.get("role") == "admin":
        return payload
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无上传权限")


@router.post("/upload")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    actor: dict = Depends(_require_upload_actor),
):
    rate_limit(request, "upload", str(actor.get("sub") or "unknown"), limit=20, window_seconds=3600, block_seconds=900)
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, detail="仅支持 JPEG、PNG、WebP 格式图片")

    content = await file.read(MAX_SIZE + 1)
    if len(content) > MAX_SIZE:
        raise HTTPException(400, detail="图片大小不能超过 5MB")

    detected = _detect_image_kind(content)
    if detected not in ALLOWED_KINDS:
        raise HTTPException(400, detail="图片内容格式不正确")

    ext = ALLOWED_KINDS[detected]
    filename = f"{uuid.uuid4().hex}{ext}"

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filepath = UPLOAD_DIR / filename
    filepath.write_bytes(content)

    return {"ok": True, "data": {"url": f"/uploads/{filename}", "filename": filename}}
