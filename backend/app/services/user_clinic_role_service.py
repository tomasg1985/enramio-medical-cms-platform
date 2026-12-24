
from sqlalchemy.orm import Session

from app.models.user_clinic_role_model import UserClinicRole

from app.repositories.user_clinic_role_repository import UserClinicRoleRepository
from app.repositories.user_clinic_repository import UserClinicRepository
from app.repositories.user_repository import UserRepository
from app.repositories.clinic_repository import ClinicRepository
from app.repositories.role_repository import RoleRepository

from app.core.exceptions import (UserNotFoundError, UserInactiveError, ClinicNotFoundError,UserClinicNotFoundError, RoleNotFoundError, RoleInactiveError, RoleNotAuthorizedError,UserClinicRoleAlreadyAssociatedError, UserClinicRoleNotFoundError
)


user_clinic_role_repository = UserClinicRoleRepository()
user_clinic_repository = UserClinicRepository()
user_repository = UserRepository()
clinic_repository = ClinicRepository()
role_repository = RoleRepository()


def create_user_clinic_role(
    db: Session,
    user_id: int,
    clinic_id: int,
    role_id: int
) -> UserClinicRole:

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

    user_clinic = user_clinic_repository.get_by_user_and_clinic(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id
    )

    if user_clinic is None:
        raise UserClinicNotFoundError()

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id
    )

    if role is None:
        raise RoleNotFoundError()

    if not role.is_active:
        raise RoleInactiveError()

    is_system_role = (
        role.is_system is True
        and role.clinic_id is None
    )

    is_custom_role = (
        role.is_system is False
        and role.clinic_id == clinic_id
    )

    if not (is_system_role or is_custom_role):
        raise RoleNotAuthorizedError()

    existing = user_clinic_role_repository.get_by_user_clinic_role(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id,
        role_id=role_id
    )

    if existing is not None:
        raise UserClinicRoleAlreadyAssociatedError()

    user_clinic_role = UserClinicRole(
        user_id=user_id,
        clinic_id=clinic_id,
        role_id=role_id
    )

    return user_clinic_role_repository.create(
        db=db,
        user_clinic_role=user_clinic_role
    )

def get_user_clinic_roles(
    db: Session,
    user_id: int,
    clinic_id: int
) -> list[UserClinicRole]:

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

    return user_clinic_role_repository.get_by_user_and_clinic(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id
    )

def get_clinic_user_roles(
    db: Session,
    clinic_id: int
) -> list[UserClinicRole]:

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id
    )

    if clinic is None:
        raise ClinicNotFoundError()

    return user_clinic_role_repository.get_by_clinic(
        db=db,
        clinic_id=clinic_id
    )


def delete_user_clinic_role(
    db: Session,
    user_id: int,
    clinic_id: int,
    role_id: int
) -> bool:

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

    user_clinic_role = user_clinic_role_repository.get_by_user_clinic_role(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id,
        role_id=role_id
    )

    if user_clinic_role is None:
        raise UserClinicRoleNotFoundError()

    return user_clinic_role_repository.delete(
        db=db,
        user_clinic_role=user_clinic_role
    )
