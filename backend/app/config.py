import os
from typing import List, Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "ASAL SEHAT Healthcare Ecosystem"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Secret Key for JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "asal-sehat-super-secure-production-secret-key-32chars-min!")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        f"sqlite:///{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'asal_sehat.db'))}"
    )
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "https://asalsehat.in",
        "https://www.asalsehat.in"
    ]
    
    # Storage
    STORAGE_TYPE: str = os.getenv("STORAGE_TYPE", "local") # local or s3
    UPLOAD_DIR: str = os.getenv(
        "UPLOAD_DIR", 
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
    )
    
    # SMS & Notifications
    SMS_PROVIDER: str = os.getenv("SMS_PROVIDER", "mock_dlt") # mock_dlt, twilio, gupshup
    SMS_SENDER_ID: str = os.getenv("SMS_SENDER_ID", "ASALSE")
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()

