"""
Authentication Schemas
JWT token related schemas.
"""

from typing import Optional
from pydantic import BaseModel, Field


class Token(BaseModel):
    """JWT token response schema."""
    
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    admin_id: str = Field(..., description="Admin user ID")
    organization_id: str = Field(..., description="Organization ID")
    organization_name: str = Field(..., description="Organization name")


class TokenPayload(BaseModel):
    """JWT token payload schema."""
    
    sub: str = Field(..., description="Subject (admin ID)")
    email: str = Field(..., description="Admin email")
    organization_id: str = Field(..., description="Organization ID")
    organization_name: str = Field(..., description="Organization name")
    exp: Optional[int] = Field(None, description="Expiration timestamp")
