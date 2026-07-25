from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./alert360_dev.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    JWT_SECRET: str = "dev_secret_change_me_in_production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    OTP_TTL_SECONDS: int = 300
    SMS_PROVIDER_API_KEY: str = ""
    SMS_PROVIDER_URL: str = ""

    S3_BUCKET: str = "alert360-media"
    S3_REGION: str = "ap-south-1"
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""
    S3_ENDPOINT_URL: str | None = None

    INTERNAL_SERVICE_API_KEY: str = "dev_internal_key"

    FCM_SERVER_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()

