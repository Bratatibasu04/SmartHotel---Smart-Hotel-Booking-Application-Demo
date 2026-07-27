"""User registration and login endpoints."""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.schemas import UserCreate, UserLogin, Token, UserOut
from app.services.user_service import user_service
from app.utils.auth_deps import get_current_user
from app.models.models import User

router = APIRouter(tags=["Auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account."""
    return user_service.register(db, user_data)


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token (also set as cookie)."""
    token_data = user_service.login(db, credentials)
    # Set cookie for browser-based sessions
    response.set_cookie(
        key="access_token",
        value=token_data.access_token,
        httponly=True,
        max_age=86400,
        samesite="lax",
    )
    return token_data


@router.post("/logout")
def logout(response: Response):
    """Clear the auth cookie."""
    response.delete_cookie("access_token")
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    """Get current authenticated user profile."""
    return current_user
