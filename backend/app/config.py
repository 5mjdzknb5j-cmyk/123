from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENV: str = "development"
    DATABASE_URL: str = ""
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "webapp_shop"
    DB_PASSWORD: str = ""
    DB_NAME: str = "webapp_shop"
    JWT_SECRET: str = "dev-secret-change-me"
    CORS_ORIGIN: str = "*"
    CORS_ORIGINS: str = ""
    TRUSTED_HOSTS: str = ""
    PUBLIC_SITE_URL: str = ""
    PORT: int = 8000
    ADMIN_INIT_PASSWORD: str = "fanshifu2026"
    ADMIN_TOKEN_HOURS: int = 12
    VIEWER_INIT_USERNAME: str = ""
    VIEWER_INIT_PASSWORD: str = ""

    SMS_PROVIDER: str = "dry_run"

    GOOGLE_CLIENT_ID: str = ""
    APPLE_SERVICE_ID: str = ""
    APPLE_TEAM_ID: str = ""

    AUTH_METHODS: str = "email"
    AUTH_REQUIRE_LOGIN_TO_ORDER: bool = True
    ALLOW_DEV_LOGIN: bool = False

    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_PUBLISHABLE_KEY: str = ""

    ADMIN_NOTIFY_EMAIL: str = ""
    ADMIN_NOTIFY_EMAIL_PASSWORD: str = ""
    GOOGLE_PLACES_API_KEY: str = ""

    @property
    def database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    @property
    def is_production(self) -> bool:
        return self.ENV.strip().lower() in {"prod", "production"}

    @property
    def cors_origins(self) -> list[str]:
        raw = self.CORS_ORIGINS or self.CORS_ORIGIN
        return [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]

    @property
    def trusted_hosts(self) -> list[str]:
        return [host.strip() for host in self.TRUSTED_HOSTS.split(",") if host.strip()]

    def validate_for_runtime(self) -> None:
        if not self.is_production:
            return
        if self.JWT_SECRET == "dev-secret-change-me" or len(self.JWT_SECRET) < 32:
            raise RuntimeError("生产环境 JWT_SECRET 必须改成 32 位以上随机密钥")
        if self.ADMIN_INIT_PASSWORD == "fanshifu2026" or len(self.ADMIN_INIT_PASSWORD) < 12:
            raise RuntimeError("生产环境 ADMIN_INIT_PASSWORD 必须改成强密码")
        if self.VIEWER_INIT_PASSWORD and len(self.VIEWER_INIT_PASSWORD) < 12:
            raise RuntimeError("生产环境 VIEWER_INIT_PASSWORD 必须至少 12 位")
        if self.ALLOW_DEV_LOGIN:
            raise RuntimeError("生产环境必须关闭 ALLOW_DEV_LOGIN")
        if "sms" in {m.strip().lower() for m in self.AUTH_METHODS.split(",")} and self.SMS_PROVIDER == "dry_run":
            raise RuntimeError("生产环境短信登录不能使用 SMS_PROVIDER=dry_run")
        if "*" in self.cors_origins:
            raise RuntimeError("生产环境 CORS_ORIGINS 不能使用 *")
        if not self.PUBLIC_SITE_URL.startswith("https://"):
            raise RuntimeError("生产环境 PUBLIC_SITE_URL 必须配置为 https:// 开头的正式域名")

    class Config:
        env_file = ("../.env", ".env")
        extra = "ignore"


settings = Settings()
