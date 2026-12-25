
from sqlalchemy.orm import Session

from app.models.permission_model import Permission

from app.repositories.permission_repository import (
    PermissionRepository,
)

from app.schemas.audit_logs_schema import AuditLogCreate

from app.services.audit_log_service import create_audit_log

from app.core.exceptions import (
    PermissionNotFoundError,
    PermissionAlreadyExistsError,
)


permission_repository = PermissionRepository()


RESERVED_PERMISSIONS = {
    ("clinic", "manage"),
}


def _is_reserved_permission(
    permission: Permission,
) -> bool:

    return (
        permission.resource,
        permission.action,
    ) in RESERVED_PERMISSIONS


def _normalize_permission_data(
    name: str,
    description: str,
    resource: str,
    action: str,
) -> dict:

    data = {
        "name": name.strip(),
        "description": description.strip(),
        "resource": resource.strip().lower(),
        "action": action.strip().lower(),
    }

    if any(not value for value in data.values()):
        raise ValueError(
            "Los campos del permiso no pueden estar vacíos."
        )

    return data


def _create_permission_audit_log(
    db: Session,
    action: str,
    permission: Permission,
    actor_user_id: int,
    metadata: dict | None = None,
) -> None:

    create_audit_log(
        db=db,
        audit_log_data=AuditLogCreate(
            action=action,
            resource_type="permission",
            resource_id=str(permission.id),
            outcome="success",
            actor_user_id=actor_user_id,
            metadata_=metadata or {},
        ),
    )


def create_permission(
    db: Session,
    name: str,
    description: str,
    resource: str,
    action: str,
    actor_user_id: int,
) -> Permission:

    try:
        data = _normalize_permission_data(
            name=name,
            description=description,
            resource=resource,
            action=action,
        )

        existing_permission = (
            permission_repository.get_by_resource_action(
                db=db,
                resource=data["resource"],
                action=data["action"],
            )
        )

        if existing_permission is not None:
            raise PermissionAlreadyExistsError(
                "Ya existe un permiso para ese recurso y acción."
            )

        permission = Permission(
            **data,
            is_active=False,
        )

        result = permission_repository.create(
            db=db,
            permission=permission,
        )

        _create_permission_audit_log(
            db=db,
            action="permission.create",
            permission=result,
            actor_user_id=actor_user_id,
            metadata={
                "name": result.name,
                "resource": result.resource,
                "action": result.action,
                "is_active": result.is_active,
            },
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def get_permissions(
    db: Session,
) -> list[Permission]:

    return permission_repository.get_permissions(
        db=db,
    )


def get_permission(
    db: Session,
    permission_id: int,
) -> Permission:

    permission = permission_repository.get_by_id(
        db=db,
        permission_id=permission_id,
    )

    if permission is None:
        raise PermissionNotFoundError(
            "No se encontró el permiso solicitado."
        )

    return permission


def update_permission(
    db: Session,
    permission_id: int,
    permission_data: dict,
    actor_user_id: int,
) -> Permission:

    try:
        permission = get_permission(
            db=db,
            permission_id=permission_id,
        )

        immutable_fields = {
            "resource",
            "action",
        }

        if immutable_fields.intersection(permission_data):
            raise ValueError(
                "Los campos 'resource' y 'action' son inmutables."
            )

        allowed_fields = {
            "name",
            "description",
            "is_active",
        }

        update_data = {
            key: value
            for key, value in permission_data.items()
            if key in allowed_fields
        }

        if not update_data:
            raise ValueError(
                "No se proporcionaron campos válidos para actualizar."
            )

        for field, value in update_data.items():
            if value is None:
                raise ValueError(
                    f"El campo '{field}' no puede ser null."
                )

        if (
            _is_reserved_permission(permission)
            and update_data.get("is_active") is False
        ):
            raise ValueError(
                "No se puede desactivar un permiso reservado."
            )

        before = {
            "name": permission.name,
            "description": permission.description,
            "resource": permission.resource,
            "action": permission.action,
            "is_active": permission.is_active,
        }

        normalized_data = _normalize_permission_data(
            name=update_data.get("name", permission.name),
            description=update_data.get(
                "description",
                permission.description,
            ),
            resource=permission.resource,
            action=permission.action,
        )

        permission.name = normalized_data["name"]
        permission.description = normalized_data["description"]

        if "is_active" in update_data:
            permission.is_active = update_data["is_active"]

        result = permission_repository.update(
            db=db,
            permission=permission,
        )

        after = {
            "name": result.name,
            "description": result.description,
            "resource": result.resource,
            "action": result.action,
            "is_active": result.is_active,
        }

        if before != after:
            _create_permission_audit_log(
                db=db,
                action="permission.update",
                permission=result,
                actor_user_id=actor_user_id,
                metadata={
                    "before": before,
                    "after": after,
                },
            )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def deactivate_permission(
    db: Session,
    permission_id: int,
    actor_user_id: int,
) -> Permission:

    try:
        permission = get_permission(
            db=db,
            permission_id=permission_id,
        )

        if _is_reserved_permission(permission):
            raise ValueError(
                "No se puede desactivar un permiso reservado."
            )

        if not permission.is_active:
            return permission

        before = {
            "is_active": permission.is_active,
        }

        permission.is_active = False

        result = permission_repository.update(
            db=db,
            permission=permission,
        )

        _create_permission_audit_log(
            db=db,
            action="permission.deactivate",
            permission=result,
            actor_user_id=actor_user_id,
            metadata={
                "before": before,
                "after": {
                    "is_active": result.is_active,
                },
            },
        )

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise
