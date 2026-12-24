
from sqlalchemy.orm import Session

from app.models.role_permission_model import RolePermission

from app.repositories.role_permission_repository import RolePermissionRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.permission_repository import PermissionRepository
from app.repositories.clinic_repository import ClinicRepository

from app.core.exceptions import RolePermissionAlreadyAssociatedError


role_permission_repository = RolePermissionRepository()
role_repository = RoleRepository()
permission_repository = PermissionRepository()
clinic_repository = ClinicRepository()


def create_role_permission(
    db: Session,
    role_id: int,
    permission_id: int,
    clinic_id: int,
) -> RolePermission | None:

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id,
    )

    if role is None:
        return None

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        return None

    if role.is_system:
        raise ValueError(
            "No se pueden modificar los permisos de un rol del sistema."
        )

    if role.clinic_id is None:
        raise ValueError(
            "Un rol personalizado debe pertenecer a una clínica."
        )

    if role.clinic_id != clinic_id:
        raise ValueError(
            "El rol no pertenece a la clínica indicada."
        )

    if not role.is_active:
        raise ValueError(
            "No se pueden modificar los permisos de un rol inactivo."
        )

    permission = permission_repository.get_by_id(
        db=db,
        permission_id=permission_id,
    )

    if permission is None:
        return None

    existing_association = (
        role_permission_repository.get_by_role_and_permission(
            db=db,
            role_id=role_id,
            permission_id=permission_id,
        )
    )

    if existing_association is not None:
        raise RolePermissionAlreadyAssociatedError()

    role_permission = RolePermission(
        role_id=role_id,
        permission_id=permission_id,
    )

    return role_permission_repository.create_role_permission(
        db=db,
        role_permission=role_permission,
    )


def get_role_permissions(
    db: Session,
    role_id: int,
    clinic_id: int,
) -> list[RolePermission] | None:

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id,
    )

    if role is None:
        return None

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        return None

    if role.is_system:
        if role.clinic_id is not None:
            raise ValueError(
                "Un rol del sistema no puede pertenecer a una clínica."
            )

        return role_permission_repository.get_by_role(
            db=db,
            role_id=role_id,
        )

    if role.clinic_id is None:
        raise ValueError(
            "Un rol personalizado debe pertenecer a una clínica."
        )

    if role.clinic_id != clinic_id:
        raise ValueError(
            "El rol no pertenece a la clínica indicada."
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
) -> bool:

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id,
    )

    if role is None:
        return False

    clinic = clinic_repository.get_by_id(
        db=db,
        clinic_id=clinic_id,
    )

    if clinic is None:
        return False

    if role.is_system:
        raise ValueError(
            "No se pueden modificar los permisos de un rol del sistema."
        )

    if role.clinic_id is None:
        raise ValueError(
            "Un rol personalizado debe pertenecer a una clínica."
        )

    if role.clinic_id != clinic_id:
        raise ValueError(
            "El rol no pertenece a la clínica indicada."
        )

    if not role.is_active:
        raise ValueError(
            "No se pueden modificar los permisos de un rol inactivo."
        )

    role_permission = (
        role_permission_repository.get_by_role_and_permission(
            db=db,
            role_id=role_id,
            permission_id=permission_id,
        )
    )

    if role_permission is None:
        return False

    return role_permission_repository.delete(
        db=db,
        role_permission_data=role_permission,
    )
