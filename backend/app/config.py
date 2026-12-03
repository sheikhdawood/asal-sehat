import os
from typing import List
from urllib.parse import urlparse
from pydantic_settings import BaseSettings

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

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

def _resolve_mongo_db_name(uri: str, explicit_name: str = "") -> str:
    if explicit_name:
        return explicit_name
    try:
        parsed = urlparse(uri)
        path_db = parsed.path.lstrip("/").split("/")[0]
        if path_db:
            return path_db
    except Exception:
        pass
    return "asalsehat_db"

class Settings(BaseSettings):
    PROJECT_NAME: str = "ASAL SEHAT Healthcare Ecosystem"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Secret Key for JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "asal-sehat-super-secure-production-secret-key-32chars-min!")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    ALGORITHM: str = "HS256"

    # Database (MongoDB)
    MONGODB_URI: str = (
        os.getenv("MONGODB_URI")
        or os.getenv("MONGO_URI")
        or "mongodb://localhost:27017/asalsehat_db"
    )
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "")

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
    STORAGE_TYPE: str = os.getenv("STORAGE_TYPE", "local")  # local or s3
    UPLOAD_DIR: str = _default_upload_dir()

    # SMS & Notifications
    SMS_PROVIDER: str = os.getenv("SMS_PROVIDER", "mock_dlt")  # mock_dlt, twilio, gupshup
    SMS_SENDER_ID: str = os.getenv("SMS_SENDER_ID", "ASALSE")

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "ignore"

settings = Settings()
settings.UPLOAD_DIR = _normalize_upload_dir(settings.UPLOAD_DIR)
settings.MONGODB_DB_NAME = _resolve_mongo_db_name(settings.MONGODB_URI, settings.MONGODB_DB_NAME)
