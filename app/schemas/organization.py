"""
Organization Schemas
Request and response schemas for organization endpoints.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
import re


class OrganizationCreate(BaseModel):
    """Schema for creating a new organization."""
    
    organization_name: str = Field(
        ..., 
        min_length=2, 
        max_length=100,
        description="Unique organization name"
    )
    email: str = Field(..., description="Admin email address")
    password: str = Field(
        ..., 
        min_length=8,
        description="Admin password (min 8 characters)"
    )
    
    @field_validator('organization_name')
    @classmethod
    def validate_org_name(cls, v: str) -> str:
        """Validate organization name format."""
        # Only allow alphanumeric, spaces, hyphens, and underscores
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', v):
            raise ValueError('Organization name can only contain letters, numbers, spaces, hyphens, and underscores')
        return v.strip()
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Basic email validation."""
        if '@' not in v or '.' not in v:
            raise ValueError('Invalid email format')
        return v.lower().strip()


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization."""
    
    organization_name: str = Field(
        ..., 
        description="Current organization name"
    )
    new_organization_name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="New organization name (optional)"
    )
    email: Optional[str] = Field(None, description="New admin email (optional)")
    password: Optional[str] = Field(
        None,
        min_length=8,
        description="New admin password (optional)"
    )
    
    @field_validator('new_organization_name')
    @classmethod
    def validate_new_org_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate new organization name format."""
        if v is None:
            return v
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', v):
            raise ValueError('Organization name can only contain letters, numbers, spaces, hyphens, and underscores')
        return v.strip()


class OrganizationGetQuery(BaseModel):
    """Schema for get organization query parameters."""
    
    organization_name: str = Field(..., description="Organization name to look up")


class OrganizationResponse(BaseModel):
    """Schema for organization response."""
    
    id: str = Field(..., description="Organization ID")
    name: str = Field(..., description="Organization name")
    collection_name: str = Field(..., description="MongoDB collection name")
    admin_email: Optional[str] = Field(None, description="Admin email address")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class OrganizationDeleteRequest(BaseModel):
    """Schema for delete organization request."""
    
    organization_name: str = Field(..., description="Organization name to delete")


class MessageResponse(BaseModel):
    """Generic message response."""
    
    message: str
    success: bool = True
    data: Optional[dict] = None
