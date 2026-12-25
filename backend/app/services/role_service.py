
from sqlalchemy.orm import Session

from app.models.role_model import Role

from app.repositories.role_repository import RoleRepository
from app.repositories.clinic_repository import ClinicRepository

from app.schemas.audit_logs_schema import AuditLogCreate
from app.services.audit_log_service import create_audit_log


role_repository = RoleRepository()
clinic_repository = ClinicRepository()


def _normalize_name(name: str) -> str:
    if not isinstance(name, str):
        raise ValueError("El nombre del rol debe ser texto.")

    normalized_name = name.strip()

    if not normalized_name:
        raise ValueError("El nombre del rol no puede estar vacío.")

    return normalized_name


def _validate_description(description: str) -> str:
    if not isinstance(description, str):
        raise ValueError("La descripción del rol debe ser texto.")

    normalized_description = description.strip()

    if not normalized_description:
        raise ValueError("La descripción del rol no puede estar vacía.")

    return normalized_description


def _belongs_to_clinic(role: Role, clinic_id: int) -> bool:

    is_valid_system_role = (
        role.is_system is True
        and role.clinic_id is None
    )

    is_valid_custom_role = (
        role.is_system is False
        and role.clinic_id == clinic_id
    )

    return is_valid_system_role or is_valid_custom_role


def _create_role_audit_log(
    db: Session,
    action: str,
    role: Role,
    clinic_id: int,
    tenant_id: int,
    actor_user_id: int,
    before: dict | None = None,
    after: dict | None = None,
) -> None:

    audit_data = AuditLogCreate(
        action=action,
        resource_type="role",
        resource_id=str(role.id),
        outcome="success",
        tenant_id=tenant_id,
        clinic_id=clinic_id,
        actor_user_id=actor_user_id,
        metadata_={
            "role_id": role.id,
            "role_name": role.name,
            "before": before,
            "after": after,
        },
    )

    create_audit_log(
        db=db,
        audit_log_data=audit_data,
    )


def _role_snapshot(role: Role) -> dict:
    return {
        "name": role.name,
        "description": role.description,
        "is_active": role.is_active,
        "is_system": role.is_system,
        "clinic_id": role.clinic_id,
    }


def create_role(
    db: Session,
    name: str,
    description: str,
    clinic_id: int,
    actor_user_id: int,
) -> Role:

    try:
        clinic = clinic_repository.get_by_id(
            db=db,
            clinic_id=clinic_id,
        )

        if clinic is None:
            raise ValueError("La clínica indicada no existe.")

        normalized_name = _normalize_name(name)
        normalized_description = _validate_description(description)

        existing_role = role_repository.get_by_name(
            db=db,
            clinic_id=clinic_id,
            name=normalized_name,
        )

        if existing_role is not None:
            raise ValueError("Ya existe un rol con ese nombre.")

        role = Role(
            name=normalized_name,
            description=normalized_description,
            is_active=False,
            clinic_id=clinic_id,
            is_system=False,
        )

        role = role_repository.create(
            db=db,
            role=role,
        )

        _create_role_audit_log(
            db=db,
            action="ROLE_CREATED",
            role=role,
            clinic_id=clinic_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
            after=_role_snapshot(role),
        )

        db.commit()

        return role

    except Exception:
        db.rollback()
        raise


def get_roles(
    db: Session,
    clinic_id: int,
) -> list[Role]:

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ValueError("La clínica indicada no existe.")

    return role_repository.get_roles(
        db=db,
        clinic_id=clinic_id,
    )


def get_role(
    db: Session,
    role_id: int,
    clinic_id: int,
) -> Role | None:

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        raise ValueError("La clínica indicada no existe.")

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id,
    )

    if role is None:
        return None

    if not _belongs_to_clinic(role, clinic_id):
        return None

    return role


def update_role(
    db: Session,
    role_id: int,
    clinic_id: int,
    actor_user_id: int,
    name: str | None = None,
    description: str | None = None,
) -> Role | None:

    try:
        
        has_changes = False
        
        clinic = clinic_repository.get_by_id(
            db=db,
            clinic_id=clinic_id,
        )

        if clinic is None:
            raise ValueError("La clínica indicada no existe.")

        role = role_repository.get_by_id(
            db=db,
            role_id=role_id,
        )

        if role is None or not _belongs_to_clinic(role, clinic_id):
            return None

        if role.is_system:
            raise ValueError(
                "No se pueden modificar roles del sistema."
            )

        if name is None and description is None:
            raise ValueError(
                "Debe proporcionarse al menos un campo para actualizar."
            )

        before = _role_snapshot(role)

        if name is not None:
            normalized_name = _normalize_name(name)

            if normalized_name.lower() != role.name.strip().lower():
                existing_role = role_repository.get_by_name(
                    db=db,
                    clinic_id=clinic_id,
                    name=normalized_name,
                )

                if (
                    existing_role is not None
                    and existing_role.id != role.id
                ):
                    raise ValueError(
                        "Ya existe un rol con ese nombre."
                    )

                role.name = normalized_name
                has_changes = True

        if description is not None:
            normalized_description = _validate_description(description)

            if normalized_description != role.description:
                role.description = normalized_description
                has_changes = True

        if not has_changes:
            raise ValueError(
                "Los datos proporcionados no generan ningún cambio."
            )

        role = role_repository.update(
            db=db,
            role=role,
        )

        after = _role_snapshot(role)

        _create_role_audit_log(
            db=db,
            action="ROLE_UPDATED",
            role=role,
            clinic_id=clinic_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
            before=before,
            after=after,
        )

        db.commit()

        return role

    except Exception:
        db.rollback()
        raise



def activate_role(
    db: Session,
    role_id: int,
    clinic_id: int,
    actor_user_id: int,
) -> Role | None:

    try:
        clinic = clinic_repository.get_by_id(
            db=db,
            clinic_id=clinic_id,
        )

        if clinic is None:
            raise ValueError("La clínica indicada no existe.")

        role = role_repository.get_by_id(
            db=db,
            role_id=role_id,
        )

        if role is None or not _belongs_to_clinic(role, clinic_id):
            return None

        if role.is_system:
            raise ValueError(
                "No se pueden activar roles del sistema mediante esta operación."
            )

        if role.is_active:
            raise ValueError(
                "El rol ya se encuentra activo."
            )

        before = _role_snapshot(role)

        role.is_active = True

        role = role_repository.update(
            db=db,
            role=role,
        )

        after = _role_snapshot(role)

        _create_role_audit_log(
            db=db,
            action="ROLE_ACTIVATED",
            role=role,
            clinic_id=clinic_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
            before=before,
            after=after,
        )

        db.commit()

        return role

    except Exception:
        db.rollback()
        raise


def deactivate_role(
    db: Session,
    role_id: int,
    clinic_id: int,
    actor_user_id: int,
) -> Role | None:

    try:
        clinic = clinic_repository.get_by_id(
            db=db,
            clinic_id=clinic_id,
        )

        if clinic is None:
            raise ValueError("La clínica indicada no existe.")

        role = role_repository.get_by_id(
            db=db,
            role_id=role_id,
        )

        if role is None or not _belongs_to_clinic(role, clinic_id):
            return None

        if role.is_system:
            raise ValueError(
                "No se pueden desactivar roles del sistema."
            )

        if not role.is_active:
            raise ValueError(
                "El rol ya se encuentra inactivo."
            )

        before = _role_snapshot(role)

        role.is_active = False

        role = role_repository.update(
            db=db,
            role=role,
        )

        after = _role_snapshot(role)

        _create_role_audit_log(
            db=db,
            action="ROLE_DEACTIVATED",
            role=role,
            clinic_id=clinic_id,
            tenant_id=clinic.tenant_id,
            actor_user_id=actor_user_id,
            before=before,
            after=after,
        )

        db.commit()

        return role

    except Exception:
        db.rollback()
        raise
