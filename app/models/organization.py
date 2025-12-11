"""
Organization Model
Represents organization documents in the master database.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(str):
    """Custom type for handling MongoDB ObjectId."""
    
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v, handler):
        if isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, str) and ObjectId.is_valid(v):
            return v
        raise ValueError("Invalid ObjectId")


class OrganizationModel(BaseModel):
    """
    Organization document model for MongoDB.
    Stored in the 'organizations' collection of the master database.
    """
    
    id: Optional[str] = Field(default=None, alias="_id")
    name: str = Field(..., description="Unique organization name")
    collection_name: str = Field(..., description="MongoDB collection name for this org")
    admin_id: Optional[str] = Field(default=None, description="Reference to admin user")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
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
    def from_mongo(cls, doc: dict) -> "OrganizationModel":
        """Create model instance from MongoDB document."""
        if doc is None:
            return None
        if "_id" in doc:
            doc["_id"] = str(doc["_id"])
        if "admin_id" in doc and doc["admin_id"]:
            doc["admin_id"] = str(doc["admin_id"])
        return cls(**doc)
