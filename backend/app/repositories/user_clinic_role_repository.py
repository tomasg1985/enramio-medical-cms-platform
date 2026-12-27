
from sqlalchemy import select, and_
from sqlalchemy.orm import Session

from app.models.user_clinic_role_model import UserClinicRole


class UserClinicRoleRepository:

    def get_by_user_clinic_role(
        self,
        db: Session,
        user_id: int,
        clinic_id: int,
        role_id: int,
    ) -> UserClinicRole | None:

        stmt = (
            select(UserClinicRole)
            .where(
                and_(
                    UserClinicRole.user_id == user_id,
                    UserClinicRole.clinic_id == clinic_id,
                    UserClinicRole.role_id == role_id,
                )
            )
        )

        return db.scalar(stmt)

    def get_by_user_and_clinic(
        self,
        db: Session,
        user_id: int,
        clinic_id: int,
    ) -> list[UserClinicRole]:

        stmt = (
            select(UserClinicRole)
            .where(
                and_(
                    UserClinicRole.user_id == user_id,
                    UserClinicRole.clinic_id == clinic_id,
                )
            )
        )

        return list(db.scalars(stmt).all())

    def get_by_clinic(
        self,
        db: Session,
        clinic_id: int,
    ) -> list[UserClinicRole]:

        stmt = (
            select(UserClinicRole)
            .where(
                and_(
                    UserClinicRole.clinic_id == clinic_id,
                )
            )
        )

        return list(db.scalars(stmt).all())

    def create(
        self,
        db: Session,
        user_clinic_role: UserClinicRole,
    ) -> UserClinicRole:

        db.add(user_clinic_role)
        db.flush()
        db.refresh(user_clinic_role)

        return user_clinic_role

    def delete(
        self,
        db: Session,
        user_clinic_role: UserClinicRole,
    ) -> bool:

        db.delete(user_clinic_role)
        db.flush()

        return True
