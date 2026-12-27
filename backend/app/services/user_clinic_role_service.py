
from sqlalchemy.orm import Session

from app.models.user_clinic_role_model import UserClinicRole

from app.repositories.user_clinic_role_repository import UserClinicRoleRepository
from app.repositories.user_clinic_repository import UserClinicRepository
from app.repositories.user_repository import UserRepository
from app.repositories.clinic_repository import ClinicRepository
from app.repositories.role_repository import RoleRepository

from app.schemas.audit_logs_schema import AuditLogCreate
from app.services.audit_log_service import create_audit_log

from app.core.exceptions import (
    UserNotFoundError,
    UserInactiveError,
    ClinicNotFoundError,
    UserClinicNotFoundError,
    RoleNotFoundError,
    RoleInactiveError,
    RoleNotAuthorizedError,
    UserClinicRoleAlreadyAssociatedError,
    UserClinicRoleNotFoundError,
    LastClinicGeneralAdminError,
)


user_clinic_role_repository = UserClinicRoleRepository()
user_clinic_repository = UserClinicRepository()
user_repository = UserRepository()
clinic_repository = ClinicRepository()
role_repository = RoleRepository()


GENERAL_ADMIN_ROLE = "CLINIC_GENERAL_ADMIN"


def _validate_user_clinic_membership(
    db: Session,
    user_id: int,
    clinic_id: int,
):
    user = user_repository.get_by_id(
        db=db,
        user_id=user_id,
    )

    if user is None:
        raise UserNotFoundError()

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ClinicNotFoundError()

    membership = user_clinic_repository.get_by_user_and_clinic(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id,
    )

    if membership is None:
        raise UserClinicNotFoundError()

    return user, clinic


def _validate_role_scope(
    role,
    clinic_id: int,
) -> None:

    is_general_admin_role = (
        role.name == GENERAL_ADMIN_ROLE
        and role.is_system is True
        and role.clinic_id is None
    )

    is_custom_role = (
        role.is_system is False
        and role.clinic_id == clinic_id
    )

    if not (is_general_admin_role or is_custom_role):
        raise RoleNotAuthorizedError()


def _is_general_admin_role(role) -> bool:
    return (
        role.name == GENERAL_ADMIN_ROLE
        and role.is_system is True
        and role.clinic_id is None
    )


def _lock_clinic(
    db: Session,
    clinic_id: int,
):
    clinic = clinic_repository.get_by_id_for_update(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ClinicNotFoundError()

    return clinic


def _create_role_audit_log(
    db: Session,
    action: str,
    user_id: int,
    clinic_id: int,
    role_id: int,
    tenant_id: int,
    actor_user_id: int,
) -> None:

    audit_data = AuditLogCreate(
        action=action,
        resource_type="user_clinic_role",
        resource_id=f"{user_id}:{clinic_id}:{role_id}",
        outcome="success",
        tenant_id=tenant_id,
        clinic_id=clinic_id,
        actor_user_id=actor_user_id,
        metadata_={
            "target_user_id": user_id,
            "clinic_id": clinic_id,
            "role_id": role_id,
        },
    )

    create_audit_log(
        db=db,
        audit_log_data=audit_data,
    )


def create_user_clinic_role(
    db: Session,
    user_id: int,
    clinic_id: int,
    role_id: int,
    actor_user_id: int,
) -> UserClinicRole:

    try:
        clinic = _lock_clinic(
            db=db,
            clinic_id=clinic_id,
        )

        user, _ = _validate_user_clinic_membership(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )

        if not user.is_active:
            raise UserInactiveError()

        role = role_repository.get_by_id(
            db=db,
            role_id=role_id,
        )

        if role is None:
            raise RoleNotFoundError()

        if not role.is_active:
            raise RoleInactiveError()

        _validate_role_scope(
            role=role,
            clinic_id=clinic_id,
        )

        existing = user_clinic_role_repository.get_by_user_clinic_role(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
        )

        if existing is not None:
            raise UserClinicRoleAlreadyAssociatedError()

        assignment = UserClinicRole(
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
        )

        assignment = user_clinic_role_repository.create(
            db=db,
            user_clinic_role=assignment,
        )

        _create_role_audit_log(
            db=db,
            action="USER_CLINIC_ROLE_ASSIGNED",
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
        )

        db.commit()

        return assignment

    except Exception:
        db.rollback()
        raise


def get_user_clinic_roles(
    db: Session,
    user_id: int,
    clinic_id: int,
) -> list[UserClinicRole]:

    _validate_user_clinic_membership(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id,
    )

    return user_clinic_role_repository.get_by_user_and_clinic(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id,
    )


def get_clinic_user_roles(
    db: Session,
    clinic_id: int,
) -> list[UserClinicRole]:

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ClinicNotFoundError()

    return user_clinic_role_repository.get_by_clinic(
        db=db,
        clinic_id=clinic_id,
    )


def delete_user_clinic_role(
    db: Session,
    user_id: int,
    clinic_id: int,
    role_id: int,
    actor_user_id: int,
) -> bool:

    try:
        clinic = _lock_clinic(
            db=db,
            clinic_id=clinic_id,
        )

        user, _ = _validate_user_clinic_membership(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )

        assignment = user_clinic_role_repository.get_by_user_clinic_role(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
        )

        if assignment is None:
            raise UserClinicRoleNotFoundError()

        role = role_repository.get_by_id(
            db=db,
            role_id=role_id,
        )

        if role is None:
            raise RoleNotFoundError()

        _validate_role_scope(
            role=role,
            clinic_id=clinic_id,
        )

        if (
            _is_general_admin_role(role)
            and user.is_active
            and role.is_active
        ):
            active_admin_count = (
                user_clinic_repository.count_active_general_admins(
                    db=db,
                    clinic_id=clinic_id,
                )
            )

            if active_admin_count <= 1:
                raise LastClinicGeneralAdminError()

        user_clinic_role_repository.delete(
            db=db,
            user_clinic_role=assignment,
        )

        _create_role_audit_log(
            db=db,
            action="USER_CLINIC_ROLE_REMOVED",
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
        )

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
