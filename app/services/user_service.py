"""User service: registration, login, and token handling."""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.user_repository import user_repository
from app.core.security import verify_password, create_access_token
from app.schemas.schemas import UserCreate, UserLogin, Token, UserOut
from app.models.models import User


class UserService:

    def register(self, db: Session, user_data: UserCreate) -> UserOut:
        if user_repository.email_exists(db, user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        user = user_repository.create(db, user_data)
        return UserOut.model_validate(user)

    def login(self, db: Session, credentials: UserLogin) -> Token:
        user = user_repository.get_by_email(db, credentials.email)
        if not user or not verify_password(credentials.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive")
        token = create_access_token({"sub": str(user.id)})
        return Token(
            access_token=token,
            token_type="bearer",
            user=UserOut.model_validate(user),
        )

    def get_user(self, db: Session, user_id: int) -> User:
        user = user_repository.get_by_id(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user


user_service = UserService()
