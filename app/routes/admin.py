"""
Admin Routes
REST API endpoints for admin authentication.
"""

from fastapi import APIRouter, HTTPException, status

from app.schemas.admin import AdminLogin
from app.schemas.auth import Token
from app.services.admin import AdminService
from app.services.auth import AuthService


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post(
    "/login",
    response_model=Token,
    summary="Admin Login",
    description="Authenticate admin and receive JWT token."
)
async def admin_login(data: AdminLogin):
    """
    Authenticate an admin user.
    
    - Validates email and password against stored credentials
    - On success, returns a JWT token containing admin and organization info
    - On failure, returns 401 Unauthorized
    
    **Request Body:**
    - `email`: Admin email address
    - `password`: Admin password
    
    **Returns:**
    - `access_token`: JWT token for authenticating subsequent requests
    - `token_type`: "bearer"
    - `admin_id`: Authenticated admin's ID
    - `organization_id`: Admin's organization ID
    - `organization_name`: Admin's organization name
    
    **Errors:**
    - 401: Invalid email or password
    """
    admin = await AdminService.authenticate(
        email=data.email,
        password=data.password
    )
    
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Create access token
    access_token = AuthService.create_access_token(
        admin_id=admin.id,
        email=admin.email,
        organization_id=admin.organization_id,
        organization_name=admin.organization_name
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        admin_id=admin.id,
        organization_id=admin.organization_id,
        organization_name=admin.organization_name
    )
