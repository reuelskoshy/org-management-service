"""
Dependencies Module
FastAPI dependency injection utilities.
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.services.auth import AuthService
from app.services.admin import AdminService
from app.schemas.auth import TokenPayload
from app.models.admin import AdminModel


# HTTP Bearer token security scheme
security = HTTPBearer()


async def get_token_payload(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> TokenPayload:
    """
    Extract and validate JWT token from request.
    
    Args:
        credentials: HTTP Bearer credentials
        
    Returns:
        TokenPayload with admin and organization info
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    token = credentials.credentials
    
    payload = AuthService.decode_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return payload


async def get_current_admin(
    payload: TokenPayload = Depends(get_token_payload)
) -> AdminModel:
    """
    Get the current authenticated admin user.
    
    Args:
        payload: Validated token payload
        
    Returns:
        AdminModel of the authenticated admin
        
    Raises:
        HTTPException: If admin not found
    """
    admin = await AdminService.get_by_id(payload.sub)
    
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return admin


def get_optional_admin(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[TokenPayload]:
    """
    Optionally get admin from token (for endpoints that work with or without auth).
    
    Args:
        credentials: Optional HTTP Bearer credentials
        
    Returns:
        TokenPayload if valid token provided, None otherwise
    """
    if credentials is None:
        return None
    
    return AuthService.decode_token(credentials.credentials)
