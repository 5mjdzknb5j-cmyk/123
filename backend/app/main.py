from pathlib import Path
import logging

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, text
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import settings
from .auth import hash_password
from .database import async_session
from .models import Admin, Base
from .routers import public, admin, auth, payment, upload, driver

logger = logging.getLogger(__name__)

settings.validate_for_runtime()

app = FastAPI(
    title="饭师傅小饭桌 API",
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None,
)

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

if settings.trusted_hosts:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response: Response = await call_next(request)
    if request.url.path.startswith("/api"):
        response.headers["Cache-Control"] = "no-store"
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), microphone=(), geolocation=()",
    )
    if settings.is_production:
        response.headers.setdefault(
            "Strict-Transport-Security",
            "max-age=31536000; includeSubDomains",
        )
    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error path=%s", request.url.path)
    return JSONResponse({"ok": False, "msg": "服务器暂时不可用，请稍后再试"}, status_code=500)


@app.get("/api/health", include_in_schema=False)
async def health():
    async with async_session() as db:
        await db.execute(text("SELECT 1"))
    return {"ok": True}


app.include_router(public.router)
app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(payment.router)
app.include_router(upload.router)
app.include_router(driver.router)


@app.on_event("startup")
async def ensure_default_admin():
    try:
        async with async_session() as db:
            if settings.database_url.startswith("sqlite"):
                async with db.bind.begin() as conn:
                    await conn.run_sync(Base.metadata.create_all)
                    result = await conn.execute(text("PRAGMA table_info(user_addresses)"))
                    existing_columns = {row[1] for row in result.fetchall()}
                    for column_name, column_sql in {
                        "contact_name": "VARCHAR(100)",
                        "contact_phone": "VARCHAR(50)",
                        "contact_wechat": "VARCHAR(100)",
                    }.items():
                        if column_name not in existing_columns:
                            await conn.execute(
                                text(f"ALTER TABLE user_addresses ADD COLUMN {column_name} {column_sql}")
                            )
                    result = await conn.execute(text("PRAGMA table_info(orders)"))
                    existing_order_columns = {row[1] for row in result.fetchall()}
                    for column_name, column_sql in {
                        "refund_amount": "DECIMAL(10, 2) DEFAULT 0",
                        "refund_reason": "TEXT",
                        "refunded_at": "DATETIME",
                    }.items():
                        if column_name not in existing_order_columns:
                            await conn.execute(
                                text(f"ALTER TABLE orders ADD COLUMN {column_name} {column_sql}")
                            )
                    await conn.execute(text("""
                        UPDATE orders
                        SET
                            refunded_at = COALESCE(refunded_at, updated_at, created_at),
                            refund_reason = COALESCE(NULLIF(refund_reason, ''), '历史退款记录'),
                            refund_amount = CASE
                                WHEN (refund_amount IS NULL OR refund_amount = 0) AND amount > 0 THEN amount
                                ELSE refund_amount
                            END
                        WHERE pay_status = 'refunded'
                    """))
            existing = (await db.execute(
                select(Admin).where(Admin.username == "admin")
            )).scalar_one_or_none()
            if not existing:
                db.add(Admin(
                    username="admin",
                    password=hash_password(settings.ADMIN_INIT_PASSWORD),
                    role="admin",
                ))
                await db.commit()
                logger.info("Default admin created: admin")
            viewer_username = settings.VIEWER_INIT_USERNAME.strip()
            viewer_password = settings.VIEWER_INIT_PASSWORD.strip()
            if viewer_username and viewer_password:
                viewer = (await db.execute(
                    select(Admin).where(Admin.username == viewer_username)
                )).scalar_one_or_none()
                hashed_password = hash_password(viewer_password)
                if viewer:
                    viewer.password = hashed_password
                    viewer.role = "viewer"
                    logger.info("Readonly viewer account updated: %s", viewer_username)
                else:
                    db.add(Admin(
                        username=viewer_username,
                        password=hashed_password,
                        role="viewer",
                    ))
                    logger.info("Readonly viewer account created: %s", viewer_username)
                await db.commit()
    except Exception as exc:
        logger.warning("Default admin bootstrap skipped: %s", exc)
