
from sqlalchemy.orm import Session

from app.models.role_permission_model import RolePermission

from app.repositories.role_permission_repository import (
    RolePermissionRepository,
)
from app.repositories.role_repository import RoleRepository
from app.repositories.permission_repository import PermissionRepository
from app.repositories.clinic_repository import ClinicRepository

from app.schemas.audit_logs_schema import AuditLogCreate

from app.services.audit_log_service import create_audit_log

from app.core.exceptions import (
    ClinicNotFoundError,
    RoleNotFoundError,
    RoleNotAuthorizedError,
    RolePermissionAlreadyAssociatedError,
    RolePermissionNotFoundError,
    PermissionNotFoundError,
    PermissionInactiveError,
)
from app.core.rbac_permissions import PLATFORM_ONLY_PERMISSIONS


role_permission_repository = RolePermissionRepository()
role_repository = RoleRepository()
permission_repository = PermissionRepository()
clinic_repository = ClinicRepository()


RESERVED_CLINIC_PERMISSIONS = {
    ("clinic", "manage"),
}


def _get_role_for_clinic(
    db: Session,
    role_id: int,
    clinic_id: int,
):

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ClinicNotFoundError()

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id,
    )

    if role is None:
        raise RoleNotFoundError()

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

    return clinic, role


def _validate_role_modification(
    role,
) -> None:

    if role.is_system:
        raise RoleNotAuthorizedError()


def _validate_permission_assignment(
    permission,
    *,
    allow_platform_permission_removal: bool = False,
) -> None:

    permission_key = (
        permission.resource.strip().lower(),
        permission.action.strip().lower(),
    )

    if permission_key in RESERVED_CLINIC_PERMISSIONS:
        raise RoleNotAuthorizedError()

    if (
        permission_key in PLATFORM_ONLY_PERMISSIONS
        and not allow_platform_permission_removal
    ):
        raise RoleNotAuthorizedError()


def _create_role_permission_audit_log(
    db: Session,
    action: str,
    role_permission: RolePermission,
    clinic,
    actor_user_id: int,
) -> None:

    create_audit_log(
        db=db,
        audit_log_data=AuditLogCreate(
            action=action,
            resource_type="role_permission",
            resource_id=(
                f"{role_permission.role_id}:"
                f"{role_permission.permission_id}"
            ),
            outcome="success",
            tenant_id=clinic.tenant_id,
            clinic_id=clinic.id,
            actor_user_id=actor_user_id,
            metadata_={
                "role_id": role_permission.role_id,
                "permission_id": role_permission.permission_id,
            },
        ),
    )


def create_role_permission(
    db: Session,
    role_id: int,
    permission_id: int,
    clinic_id: int,
    actor_user_id: int,
) -> RolePermission:

    try:
        clinic, role = _get_role_for_clinic(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
        )

        _validate_role_modification(
            role=role,
        )

        permission = permission_repository.get_by_id(
            db=db,
            permission_id=permission_id,
        )

        if permission is None:
            raise PermissionNotFoundError()

        if not permission.is_active:
            raise PermissionInactiveError()

        _validate_permission_assignment(
            permission=permission,
        )

        existing = (
            role_permission_repository.get_by_role_and_permission(
                db=db,
                role_id=role_id,
                permission_id=permission_id,
            )
        )

        if existing is not None:
            raise RolePermissionAlreadyAssociatedError()

        role_permission = RolePermission(
            role_id=role_id,
            permission_id=permission_id,
        )

        result = role_permission_repository.create(
            db=db,
            role_permission=role_permission,
        )

        _create_role_permission_audit_log(
            db=db,
            action="role_permission.create",
            role_permission=result,
            clinic=clinic,
            actor_user_id=actor_user_id,
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def get_role_permissions(
    db: Session,
    role_id: int,
    clinic_id: int,
) -> list[RolePermission]:

    _get_role_for_clinic(
        db=db,
        role_id=role_id,
        clinic_id=clinic_id,
    )

    return role_permission_repository.get_by_role(
        db=db,
        role_id=role_id,
    )


def delete_role_permission(
    db: Session,
    role_id: int,
    permission_id: int,
    clinic_id: int,
    actor_user_id: int,
) -> bool:

    try:
        clinic, role = _get_role_for_clinic(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
        )

        _validate_role_modification(
            role=role,
        )

        association = (
            role_permission_repository.get_by_role_and_permission(
                db=db,
                role_id=role_id,
                permission_id=permission_id,
            )
        )

        if association is None:
            raise RolePermissionNotFoundError()

        permission = permission_repository.get_by_id(
            db=db,
            permission_id=permission_id,
        )

        if permission is None:
            raise PermissionNotFoundError()

        _validate_permission_assignment(
            permission=permission,
            allow_platform_permission_removal=True,
        )

        result = role_permission_repository.delete(
            db=db,
            role_permission_data=association,
        )

        if not result:
            raise RolePermissionNotFoundError()

        _create_role_permission_audit_log(
            db=db,
            action="role_permission.delete",
            role_permission=association,
            clinic=clinic,
            actor_user_id=actor_user_id,
        )

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise
