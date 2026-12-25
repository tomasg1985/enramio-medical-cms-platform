
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session

from app.models.user_clinic_model import UserClinic
from app.models.user_clinic_role_model import UserClinicRole
from app.models.user_model import User
from app.models.role_model import Role


class UserClinicRepository:

    def create(
        self,
        db: Session,
        user_clinic: UserClinic
    ) -> UserClinic:

        db.add(user_clinic)
        db.flush()
        db.refresh(user_clinic)

        return user_clinic

    def get_by_user_and_clinic(
        self,
        db: Session,
        user_id: int,
        clinic_id: int
    ) -> UserClinic | None:

        statement = select(UserClinic).where(
            UserClinic.user_id == user_id,
            UserClinic.clinic_id == clinic_id
        )

        return db.execute(statement).scalar_one_or_none()

    def get_by_user(
        self,
        db: Session,
        user_id: int
    ) -> list[UserClinic]:

        statement = select(UserClinic).where(
            UserClinic.user_id == user_id
        )

        return list(db.execute(statement).scalars().all())

    def get_by_clinic(
        self,
        db: Session,
        clinic_id: int
    ) -> list[UserClinic]:

        statement = select(UserClinic).where(
            UserClinic.clinic_id == clinic_id
        )

        return list(db.execute(statement).scalars().all())

    def count_active_general_admins(
        self,
        db: Session,
        clinic_id: int
    ) -> int:

        statement = (
            select(func.count(func.distinct(User.id)))
            .select_from(UserClinicRole)
            .join(
                User,
                User.id == UserClinicRole.user_id
            )
            .join(
                Role,
                Role.id == UserClinicRole.role_id
            )
            .join(
                UserClinic,
                and_(
                    UserClinic.user_id == UserClinicRole.user_id,
                    UserClinic.clinic_id == UserClinicRole.clinic_id
                )
            )
            .where(
                and_(
                    UserClinicRole.clinic_id == clinic_id,
                    User.is_active.is_(True),
                    Role.name == "CLINIC_GENERAL_ADMIN",
                    Role.is_system.is_(True),
                    Role.clinic_id.is_(None),
                    Role.is_active.is_(True)
                )
            )
        )

        return db.execute(statement).scalar_one()

    def delete(
        self,
        db: Session,
        user_clinic_data: UserClinic
    ) -> bool:

        db.delete(user_clinic_data)
        db.flush()

        return True
