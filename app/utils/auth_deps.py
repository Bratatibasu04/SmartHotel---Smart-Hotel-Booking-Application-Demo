"""Authentication dependency: extract and validate JWT from cookie or header."""
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.core.security import decode_access_token
from app.repositories.user_repository import user_repository
from app.models.models import User
from typing import Optional


def _get_token(request: Request) -> Optional[str]:
    # Authorization header takes precedence over cookie (allows multi-user API testing
    # and lets different users make concurrent requests from the same client session).
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header[7:]
    # Fallback: HttpOnly cookie for browser sessions
    token = request.cookies.get("access_token")
    if token:
        return token
    return None


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = _get_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    user = user_repository.get_by_id(db, int(payload["sub"]))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def get_optional_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    try:
        return get_current_user(request, db)
    except HTTPException:
        return None
