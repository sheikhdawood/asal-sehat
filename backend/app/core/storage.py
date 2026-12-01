import os
import uuid
import shutil
from typing import Optional
from app.config import settings

class StorageService:
    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(os.path.join(self.upload_dir, "prescriptions"), exist_ok=True)
        os.makedirs(os.path.join(self.upload_dir, "invoices"), exist_ok=True)
        os.makedirs(os.path.join(self.upload_dir, "reports"), exist_ok=True)

    def save_file(self, content_bytes: bytes, category: str, filename: str) -> str:
        """Saves file to storage and returns relative path identifier"""
        cat_dir = os.path.join(self.upload_dir, category)
        os.makedirs(cat_dir, exist_ok=True)
        clean_name = f"{uuid.uuid4().hex[:8]}_{filename}"
        full_path = os.path.join(cat_dir, clean_name)
        with open(full_path, "wb") as f:
            f.write(content_bytes)
        return f"/api/v1/storage/{category}/{clean_name}"

    def get_file_path(self, category: str, filename: str) -> Optional[str]:
        full_path = os.path.join(self.upload_dir, category, filename)
        if os.path.exists(full_path):
            return full_path
        return None

storage_service = StorageService()

