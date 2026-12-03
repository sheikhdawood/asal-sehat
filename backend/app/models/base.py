from datetime import datetime, date, time
from typing import Any, ClassVar, Dict, Optional
from pydantic import BaseModel, Field

from app.database import new_id


class MongoDocument(BaseModel):
    """Base Pydantic document model for PyMongo collections."""

    COLLECTION_NAME: ClassVar[str] = ""
    id: str = Field(default_factory=new_id)

    def to_mongo(self, exclude_none: bool = False) -> Dict[str, Any]:
        data = self.model_dump(exclude_none=exclude_none)
        data["_id"] = data["id"]
        for key, value in list(data.items()):
            if isinstance(value, datetime):
                continue
            if isinstance(value, date):
                data[key] = value.isoformat()
            elif isinstance(value, time):
                data[key] = value.strftime("%H:%M:%S")
        return data

    @classmethod
    def from_mongo(cls, doc: Optional[Dict[str, Any]]):
        if not doc:
            return None
        cleaned = dict(doc)
        if "id" not in cleaned and "_id" in cleaned:
            cleaned["id"] = str(cleaned["_id"])
        cleaned.pop("_id", None)
        return cls.model_validate(cleaned)
