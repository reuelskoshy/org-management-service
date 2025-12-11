"""
Admin Model
Represents admin user documents in the master database.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr
from bson import ObjectId


class AdminModel(BaseModel):
    """
    Admin user document model for MongoDB.
    Stored in the 'admins' collection of the master database.
    """
    
    id: Optional[str] = Field(default=None, alias="_id")
    email: str = Field(..., description="Admin email address")
    password_hash: str = Field(..., description="Bcrypt hashed password")
    organization_id: Optional[str] = Field(default=None, description="Reference to organization")
    organization_name: str = Field(..., description="Organization name for quick lookup")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda v: v.isoformat()
        }
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for MongoDB insertion."""
        data = self.model_dump(by_alias=True, exclude_none=True)
        if "_id" in data and data["_id"]:
            data["_id"] = ObjectId(data["_id"])
        return data
    
    @classmethod
    def from_mongo(cls, doc: dict) -> "AdminModel":
        """Create model instance from MongoDB document."""
        if doc is None:
            return None
        if "_id" in doc:
            doc["_id"] = str(doc["_id"])
        if "organization_id" in doc and doc["organization_id"]:
            doc["organization_id"] = str(doc["organization_id"])
        return cls(**doc)
