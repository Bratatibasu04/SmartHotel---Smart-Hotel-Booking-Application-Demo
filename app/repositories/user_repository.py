"""User repository: database operations for User model."""
from sqlalchemy.orm import Session
from app.models.models import User
from app.core.security import get_password_hash
from app.schemas.schemas import UserCreate
from typing import Optional


class UserRepository:

    def get_by_id(self, db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def create(self, db: Session, user_data: UserCreate) -> User:
        hashed = get_password_hash(user_data.password)
        user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            hashed_password=hashed,
            phone=user_data.phone,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def email_exists(self, db: Session, email: str) -> bool:
        return db.query(User).filter(User.email == email).count() > 0


user_repository = UserRepository()
