from sqlalchemy import select, and_
from sqlalchemy.orm import Session

from app.models.user_role_model import UserRole


class UserRoleRepository:

    def get_by_user_and_role(
        self,
        db: Session,
        user_id: int,
        role_id: int,
    ) -> UserRole | None:

        stmt = (
            select(UserRole)
            .where(
                and_(
                    UserRole.user_id == user_id,
                    UserRole.role_id == role_id,
                )
            )
        )

        return db.scalar(stmt)

    def get_by_user(
        self,
        db: Session,
        user_id: int,
    ) -> list[UserRole]:

        stmt = (
            select(UserRole)
            .where(
                and_(
                    UserRole.user_id == user_id,
                )
            )
        )

        return list(db.scalars(stmt).all())

    def create(
        self,
        db: Session,
        user_role: UserRole,
    ) -> UserRole:

        db.add(user_role)
        db.flush()
        db.refresh(user_role)

        return user_role

    def delete(
        self,
        db: Session,
        user_role: UserRole,
    ) -> bool:

        db.delete(user_role)
        db.flush()

        return True