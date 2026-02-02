"""
SynOPS360 API - Authentication Service
"""
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from syn360_api.config import get_settings
from syn360_api.models.user import User
from syn360_api.models.organization import Organization

settings = get_settings()

# Password hashing context using Argon2
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


class AuthService:
    """Authentication service for handling user auth operations."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using Argon2."""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(
        user_id: UUID,
        org_id: UUID,
        role: str,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """Create a JWT access token."""
        if expires_delta is None:
            expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
        
        expire = datetime.utcnow() + expires_delta
        to_encode = {
            "sub": str(user_id),
            "org_id": str(org_id),
            "role": role,
            "exp": expire,
            "type": "access",
        }
        return jwt.encode(
            to_encode,
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm,
        )
    
    @staticmethod
    def create_refresh_token(
        user_id: UUID,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """Create a JWT refresh token."""
        if expires_delta is None:
            expires_delta = timedelta(days=settings.refresh_token_expire_days)
        
        expire = datetime.utcnow() + expires_delta
        to_encode = {
            "sub": str(user_id),
            "exp": expire,
            "type": "refresh",
        }
        return jwt.encode(
            to_encode,
            settings.refresh_secret,
            algorithm=settings.jwt_algorithm,
        )
    
    @staticmethod
    def decode_access_token(token: str) -> Optional[dict]:
        """Decode and validate an access token."""
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=[settings.jwt_algorithm],
            )
            if payload.get("type") != "access":
                return None
            return payload
        except JWTError:
            return None
    
    @staticmethod
    def decode_refresh_token(token: str) -> Optional[dict]:
        """Decode and validate a refresh token."""
        try:
            payload = jwt.decode(
                token,
                settings.refresh_secret,
                algorithms=[settings.jwt_algorithm],
            )
            if payload.get("type") != "refresh":
                return None
            return payload
        except JWTError:
            return None
    
    @classmethod
    def authenticate_user(
        cls,
        db: Session,
        email: str,
        password: str,
    ) -> Optional[User]:
        """Authenticate a user by email and password."""
        user = db.query(User).filter(
            User.email == email,
            User.is_active == True,
        ).first()
        
        if not user:
            return None
        
        if not cls.verify_password(password, user.password_hash):
            return None
        
        return user
    
    @classmethod
    def get_user_by_id(cls, db: Session, user_id: UUID) -> Optional[User]:
        """Get a user by ID."""
        return db.query(User).filter(
            User.id == user_id,
            User.is_active == True,
        ).first()
    
    @classmethod
    def update_last_login(cls, db: Session, user: User) -> None:
        """Update user's last login timestamp."""
        user.last_login = datetime.utcnow()
        db.commit()
