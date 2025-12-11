"""
Admin Schemas
Request and response schemas for admin endpoints.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class AdminLogin(BaseModel):
    """Schema for admin login request."""
    
    email: str = Field(..., description="Admin email address")
    password: str = Field(..., description="Admin password")
    
    @field_validator('email')
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normalize email to lowercase."""
        return v.lower().strip()


class AdminResponse(BaseModel):
    """Schema for admin response (excludes password)."""
    
    id: str = Field(..., description="Admin ID")
    email: str = Field(..., description="Admin email")
    organization_id: str = Field(..., description="Associated organization ID")
    organization_name: str = Field(..., description="Associated organization name")
    created_at: datetime = Field(..., description="Account creation timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
