from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user_model import User


class UserRepository:

    def get_by_id(self, db: Session, user_id: int) -> User | None:
        statement = (
            select(User)
            .where(User.id == user_id)
        )

        result = db.execute(statement)
        return result.scalar_one_or_none()

    def get_by_email(self, db: Session, email: str) -> User | None:
        statement = (
            select(User)
            .where(User.email == email)
        )

        result = db.execute(statement)
        return result.scalar_one_or_none()

    def get_users(self, db: Session) -> list[User]:
        statement = select(User)

        result = db.execute(statement)
        return result.scalars().all()

    def create(self, db: Session, user: User) -> User:
        db.add(user)
        db.flush()
        db.refresh(user)

        return user

    def update(self, db: Session, user: User) -> User:
        db.flush()
        db.refresh(user)

        return user

    def delete(self, db: Session, user: User) -> bool:
        db.delete(user)
        db.flush()

        return True
