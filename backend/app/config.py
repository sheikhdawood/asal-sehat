import os
from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

def _normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url

def _normalize_upload_dir(path: str) -> str:
    if IS_VERCEL and not (path == "/tmp" or path.startswith("/tmp/")):
        return "/tmp/uploads"
    return path

def _default_upload_dir() -> str:
    env_dir = os.getenv("UPLOAD_DIR")
    if env_dir:
        return _normalize_upload_dir(env_dir)
    if IS_VERCEL:
        return "/tmp/uploads"
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))

class Settings(BaseSettings):
    PROJECT_NAME: str = "ASAL SEHAT Healthcare Ecosystem"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Secret Key for JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "asal-sehat-super-secure-production-secret-key-32chars-min!")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    ALGORITHM: str = "HS256"

    # Database (PostgreSQL - supports DATABASE_URL as well as Vercel Postgres POSTGRES_URL)
    DATABASE_URL: str = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("POSTGRES_URL_NON_POOLING")
        or "postgresql://asalsehat:asalsehat_pass@localhost:5432/asalsehat_db"
    )

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_postgres_url(cls, v: str) -> str:
        if isinstance(v, str):
            return _normalize_database_url(v)
        return v

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "https://asalsehat.in",
        "https://www.asalsehat.in",
        "https://asal-sehat.vercel.app"
    ]

    # Storage (Vercel serverless filesystem is read-only except /tmp)
    STORAGE_TYPE: str = os.getenv("STORAGE_TYPE", "local") # local or s3
    UPLOAD_DIR: str = _default_upload_dir()

    # SMS & Notifications
    SMS_PROVIDER: str = os.getenv("SMS_PROVIDER", "mock_dlt") # mock_dlt, twilio, gupshup
    SMS_SENDER_ID: str = os.getenv("SMS_SENDER_ID", "ASALSE")

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
settings.DATABASE_URL = _normalize_database_url(settings.DATABASE_URL)
settings.UPLOAD_DIR = _normalize_upload_dir(settings.UPLOAD_DIR)
