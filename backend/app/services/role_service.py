from sqlalchemy.orm import Session

from app.models.role_model import Role
from app.repositories.role_repository import RoleRepository

role_repository = RoleRepository()


def create_role(
    db: Session,
    name: str,
    description: str,
    clinic_id: int
) -> Role:

    existing_role = role_repository.get_by_name(
        db=db,
        clinic_id=clinic_id,
        name=name
    )

    if existing_role is not None:
        raise ValueError("Ya existe un rol con ese nombre")

    role = Role(
        name=name,
        description=description,
        is_active=False,
        clinic_id=clinic_id,
        is_system=False
    )

    return role_repository.create(
        db=db,
        role=role
    )


def get_roles(
    db: Session,
    clinic_id: int
) -> list[Role]:

    return role_repository.get_roles(
        db=db,
        clinic_id=clinic_id
    )


def get_role(
    db: Session,
    role_id: int,
    clinic_id: int
) -> Role | None:

    role = role_repository.get_by_id(
        db=db,
        role_id=role_id
    )

    if role is None:
        return None

    if role.is_system and role.clinic_id is None:
        return role

    if not role.is_system and role.clinic_id == clinic_id:
        return role

    return None


def update_role(
    db: Session,
    role_id: int,
    name: str,
    description: str,
    clinic_id: int
) -> Role | None:

    role = get_role(
        db=db,
        role_id=role_id,
        clinic_id=clinic_id
    )

    if role is None:
        return None

    if role.is_system:
        raise ValueError(
            "No se pueden modificar roles del sistema"
        )

    if role.name != name:

        existing_role = role_repository.get_by_name(
            db=db,
            clinic_id=clinic_id,
            name=name
        )

        if existing_role is not None and existing_role.id != role.id:
            raise ValueError(
                "Ya existe un rol con ese nombre"
            )

    role.name = name
    role.description = description

    return role_repository.update(
        db=db,
        role=role
    )


def deactivate_role(
    db: Session,
    role_id: int,
    clinic_id: int
) -> Role | None:

    role = get_role(
        db=db,
        role_id=role_id,
        clinic_id=clinic_id
    )

    if role is None:
        return None

    if role.is_system:
        raise ValueError(
            "No se pueden desactivar roles del sistema"
        )

    return role_repository.deactivate(
        db=db,
        role=role
    )
