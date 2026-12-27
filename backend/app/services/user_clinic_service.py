
from sqlalchemy.orm import Session

from app.models.user_clinic_model import UserClinic

from app.repositories.user_clinic_repository import UserClinicRepository
from app.repositories.user_repository import UserRepository
from app.repositories.clinic_repository import ClinicRepository
from app.repositories.user_clinic_role_repository import (
    UserClinicRoleRepository,
)

from app.schemas.audit_logs_schema import AuditLogCreate
from app.services.audit_log_service import create_audit_log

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


GENERAL_ADMIN_ROLE = "CLINIC_GENERAL_ADMIN"


def _create_membership_audit_log(
    db: Session,
    action: str,
    user_id: int,
    clinic_id: int,
    tenant_id: int,
    actor_user_id: int,
    affected_roles: list | None = None,
) -> None:

    audit_data = AuditLogCreate(
        action=action,
        resource_type="user_clinic",
        resource_id=f"{user_id}:{clinic_id}",
        outcome="success",
        tenant_id=tenant_id,
        clinic_id=clinic_id,
        actor_user_id=actor_user_id,
        metadata_={
            "target_user_id": user_id,
            "clinic_id": clinic_id,
            "affected_roles": affected_roles or [],
        },
    )

    create_audit_log(
        db=db,
        audit_log_data=audit_data,
    )


def _is_general_admin_assignment(assignment) -> bool:
    role = assignment.role

    return (
        role.name == GENERAL_ADMIN_ROLE
        and role.is_system is True
        and role.clinic_id is None
        and role.is_active is True
    )


def create_user_clinic(
    db: Session,
    user_id: int,
    clinic_id: int,
    actor_user_id: int,
) -> UserClinic:

    try:
        user = user_repository.get_by_id(
            db=db,
            user_id=user_id,
        )

        if user is None:
            raise UserNotFoundError()

        if not user.is_active:
            raise UserInactiveError()

        clinic = clinic_repository.get_by_id_for_update(
            db=db,
            clinic_id=clinic_id,
        )

        if clinic is None:
            raise ClinicNotFoundError()

        existing = user_clinic_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )

        if existing is not None:
            raise UserClinicAlreadyAssociatedError()

        user_clinic = UserClinic(
            user_id=user_id,
            clinic_id=clinic_id,
        )

        result = user_clinic_repository.create(
            db=db,
            user_clinic=user_clinic,
        )

        _create_membership_audit_log(
            db=db,
            action="USER_CLINIC_CREATED",
            user_id=user_id,
            clinic_id=clinic_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def get_user_clinic(
    db: Session,
    user_id: int,
    clinic_id: int,
) -> UserClinic:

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

    user_clinic = user_clinic_repository.get_by_user_and_clinic(
        db=db,
        user_id=user_id,
        clinic_id=clinic_id,
    )

    if user_clinic is None:
        raise UserClinicNotFoundError()

    return user_clinic


def get_user_clinics(
    db: Session,
    user_id: int,
) -> list[UserClinic]:

    user = user_repository.get_by_id(
        db=db,
        user_id=user_id,
    )

    if user is None:
        raise UserNotFoundError()

    return user_clinic_repository.get_by_user(
        db=db,
        user_id=user_id,
    )


def get_clinic_users(
    db: Session,
    clinic_id: int,
) -> list[UserClinic]:

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ClinicNotFoundError()

    return user_clinic_repository.get_by_clinic(
        db=db,
        clinic_id=clinic_id,
    )


def is_user_associated_with_clinic(
    db: Session,
    user_id: int,
    clinic_id: int,
) -> bool:

    return (
        user_clinic_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )
        is not None
    )


def delete_user_clinic(
    db: Session,
    user_id: int,
    clinic_id: int,
    actor_user_id: int,
) -> bool:

    try:
        clinic = clinic_repository.get_by_id_for_update(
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

        user = user_repository.get_by_id(
            db=db,
            user_id=user_id,
        )

        if user is None:
            raise UserNotFoundError()

        user_roles = user_clinic_role_repository.get_by_user_and_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )

        is_general_admin = (
            user.is_active
            and any(
                _is_general_admin_assignment(assignment)
                for assignment in user_roles
            )
        )

        if is_general_admin:

            admin_count = (
                user_clinic_repository.count_active_general_admins(
                    db=db,
                    clinic_id=clinic_id,
                )
            )

            if admin_count <= 1:
                raise LastClinicGeneralAdminError()

        affected_roles = [
            {
                "role_id": assignment.role_id,
                "role_name": assignment.role.name,
                "is_system": assignment.role.is_system,
            }
            for assignment in user_roles
        ]

        _create_membership_audit_log(
            db=db,
            action="USER_CLINIC_REMOVED",
            user_id=user_id,
            clinic_id=clinic_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
            affected_roles=affected_roles,
        )

        result = user_clinic_repository.delete(
            db=db,
            user_clinic_data=membership,
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise
