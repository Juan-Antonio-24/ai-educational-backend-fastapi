from datetime import datetime, timedelta, timezone
import hashlib
import secrets
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from fastapi import Depends
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from app.api.config.db import get_db
from app.api.config.config import settings
from app.api.model.User import User
from app.api.model.Role import Role
from app.api.exception.AuthException import (
    credentials_exception,
    expired_token_exception,
    invalid_credentials_exception,
    forbidden_exception
)

# Password hashing configuration
password_hash = PasswordHash.recommended()

# HTTP bearer token configuration
oauth2_scheme = HTTPBearer()

def hash_password(plain: str) -> str:
    """Generate a secure hash from a plain password."""
    
    return password_hash.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain password against its stored hash."""
    
    return password_hash.verify(plain, hashed)


def create_access_token(sub: str) -> str:
    """Create a JWT access token with an expiration time."""
    
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.JWT_EXPIRES_MIN
    )
    
    payload = {
        "sub": sub,
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG
    )

def decode_token(token: str) -> dict:
    """Decode and validate a JWT access token."""
    
    return jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALG]
    )

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Retrieve the authenticated user from the JWT access token."""

    token = credentials.credentials

    try:
        payload = decode_token(token)
        sub = payload.get("sub")

        if not isinstance(sub, str) or not sub.isdecimal():
            raise credentials_exception()

        user_id = int(sub)

    except ExpiredSignatureError:
        raise expired_token_exception()

    except InvalidTokenError:
        raise credentials_exception()

    user = db.get(User, user_id)

    if not user:
        raise invalid_credentials_exception()

    return user

def require_roles(*roles: Role):
    """Restrict endpoint access to users with specific roles."""

    def evaluation(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise forbidden_exception()
        return user
    return evaluation

def hash_reset_token(token: str) -> str:
    """Generate a hash from a password reset token."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def generate_reset_token() -> str:
    """Generate a secure password reset token."""

    return secrets.token_urlsafe(32)