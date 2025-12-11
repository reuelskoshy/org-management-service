"""
Authentication Service
Handles password hashing and JWT token operations.
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import get_settings
from app.schemas.auth import TokenPayload


class AuthService:
    """
    Authentication service class.
    Provides password hashing and JWT token utilities.
    """
    
    # Password hashing context using bcrypt
    # truncate_error=False allows bcrypt to handle long passwords by truncating
    pwd_context = CryptContext(
        schemes=["bcrypt"],
        deprecated="auto",
        bcrypt__rounds=12
    )
    
    @classmethod
    def hash_password(cls, password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password string
        """
        # Ensure password is encoded as UTF-8 and truncated to 72 bytes for bcrypt
        password_bytes = password.encode('utf-8')[:72]
        password_truncated = password_bytes.decode('utf-8', errors='ignore')
        return cls.pwd_context.hash(password_truncated)
    
    @classmethod
    def verify_password(cls, plain_password: str, hashed_password: str) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            plain_password: Plain text password to verify
            hashed_password: Stored hash to compare against
            
        Returns:
            True if password matches, False otherwise
        """
        # Ensure password is encoded as UTF-8 and truncated to 72 bytes (same as hash_password)
        password_bytes = plain_password.encode('utf-8')[:72]
        password_truncated = password_bytes.decode('utf-8', errors='ignore')
        return cls.pwd_context.verify(password_truncated, hashed_password)
    
    @classmethod
    def create_access_token(
        cls,
        admin_id: str,
        email: str,
        organization_id: str,
        organization_name: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a JWT access token.
        
        Args:
            admin_id: Admin user ID (subject)
            email: Admin email
            organization_id: Associated organization ID
            organization_name: Associated organization name
            expires_delta: Optional custom expiration time
            
        Returns:
            Encoded JWT token string
        """
        settings = get_settings()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.access_token_expire_minutes
            )
        
        payload = {
            "sub": admin_id,
            "email": email,
            "organization_id": organization_id,
            "organization_name": organization_name,
            "exp": expire
        }
        
        encoded_jwt = jwt.encode(
            payload,
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm
        )
        
        return encoded_jwt
    
    @classmethod
    def decode_token(cls, token: str) -> Optional[TokenPayload]:
        """
        Decode and validate a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            TokenPayload if valid, None if invalid or expired
        """
        settings = get_settings()
        
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=[settings.jwt_algorithm]
            )
            
            return TokenPayload(
                sub=payload.get("sub"),
                email=payload.get("email"),
                organization_id=payload.get("organization_id"),
                organization_name=payload.get("organization_name"),
                exp=payload.get("exp")
            )
        except JWTError:
            return None
