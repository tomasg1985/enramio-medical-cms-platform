
from sqlalchemy.orm import Session

from app.models.user_clinic_model import UserClinic

from app.repositories.user_clinic_repository import UserClinicRepository
from app.repositories.user_repository import UserRepository
from app.repositories.clinic_repository import ClinicRepository
from app.repositories.user_clinic_role_repository import UserClinicRoleRepository

from app.core.exceptions import (
    UserNotFoundError,
    UserInactiveError,
    ClinicNotFoundError,
    UserClinicNotFoundError,
    UserClinicAlreadyAssociatedError,
    LastClinicGeneralAdminError,
)


user_clinic_repository = UserClinicRepository()
user_repository = UserRepository()
clinic_repository = ClinicRepository()
user_clinic_role_repository = UserClinicRoleRepository()


def create_user_clinic(
    db: Session,
    user_id: int,
    clinic_id: int
) -> UserClinic:

    try:
        user = user_repository.get_by_id(
            db=db,
            user_id=user_id
        )

        if user is None:
            raise UserNotFoundError()

        if not user.is_active:
            raise UserInactiveError()

        clinic = clinic_repository.get_by_id(
            db=db,
            clinic_id=clinic_id
        )

        if clinic is None:
            raise ClinicNotFoundError()

        existing = user_clinic_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id
        )

        if existing is not None:
            raise UserClinicAlreadyAssociatedError()

        user_clinic = UserClinic(
            user_id=user_id,
            clinic_id=clinic_id
        )

        result = user_clinic_repository.create(
            db=db,
            user_clinic=user_clinic
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def get_user_clinic(
    db: Session,
    user_id: int,
    clinic_id: int
) -> UserClinic:

    user = user_repository.get_by_id(
        db=db,
        user_id=user_id
    )

    if user is None:
        raise UserNotFoundError()

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id
    )

    if clinic is None:
        raise ClinicNotFoundError()

    user_clinic = user_clinic_repository.get_by_user_and_clinic(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id
    )

    if user_clinic is None:
        raise UserClinicNotFoundError()

    return user_clinic


def get_user_clinics(
    db: Session,
    user_id: int
) -> list[UserClinic]:

    user = user_repository.get_by_id(
        db=db,
        user_id=user_id
    )

    if user is None:
        raise UserNotFoundError()

    return user_clinic_repository.get_by_user(
        db=db,
        user_id=user_id
    )


def get_clinic_users(
    db: Session,
    clinic_id: int
) -> list[UserClinic]:

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id
    )

    if clinic is None:
        raise ClinicNotFoundError()

    return user_clinic_repository.get_by_clinic(
        db=db,
        clinic_id=clinic_id
    )


def is_user_associated_with_clinic(
    db: Session,
    user_id: int,
    clinic_id: int
) -> bool:

    return (
        user_clinic_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id
        )
        is not None
    )
    

def delete_user_clinic(
    db: Session,
    user_id: int,
    clinic_id: int
) -> bool:

    try:
        clinic = clinic_repository.get_by_id_for_update(
            db=db,
            clinic_id=clinic_id
        )

        if clinic is None:
            raise ClinicNotFoundError()

        membership = user_clinic_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id
        )

        if membership is None:
            raise UserClinicNotFoundError()

        user_roles = user_clinic_role_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id
        )

        is_general_admin = any(
            assignment.role.name == "CLINIC_GENERAL_ADMIN"
            and assignment.role.is_system is True
            and assignment.role.clinic_id is None
            for assignment in user_roles
        )

        if is_general_admin:
            admin_count = (
                user_clinic_repository.count_active_general_admins(
                    db=db,
                    clinic_id=clinic_id
                )
            )

            if admin_count <= 1:
                raise LastClinicGeneralAdminError()

        result = user_clinic_repository.delete(
            db=db,
            user_clinic_data=membership
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise
