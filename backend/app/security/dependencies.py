
from typing import Callable

from fastapi import Depends, HTTPException, Path, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.user_model import User
from app.models.user_clinic_model import UserClinic
from app.models.user_clinic_role_model import UserClinicRole
from app.models.user_role_model import UserRole
from app.models.role_model import Role
from app.models.role_permission_model import RolePermission
from app.models.permission_model import Permission

from app.repositories.user_repository import UserRepository

from app.security.jwt_handler import decode_access_token


security = HTTPBearer(auto_error=False)

user_repository = UserRepository()

PLATFORM_SUPERADMIN_ROLE = "PLATFORM_SUPERADMIN"


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    Obtiene el usuario autenticado a partir de un JWT válido.
    """

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No se proporcionaron credenciales.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(credentials.credentials)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    subject = payload.get("sub")

    if not isinstance(subject, str):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = user_repository.get_by_id(
        db=db,
        user_id=user_id,
    )

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no autorizado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_platform_superadmin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    """
    Exige que el usuario tenga asignado el rol global
    PLATFORM_SUPERADMIN.

    El rol debe:
    - Estar activo.
    - Ser un rol de sistema.
    - No pertenecer a ninguna clínica.
    """

    statement = (
        select(UserRole.user_id)
        .select_from(UserRole)
        .join(
            Role,
            Role.id == UserRole.role_id,
        )
        .where(
            and_(
                UserRole.user_id == current_user.id,
                Role.name == PLATFORM_SUPERADMIN_ROLE,
                Role.is_active.is_(True),
                Role.is_system.is_(True),
                Role.clinic_id.is_(None),
            )
        )
        .limit(1)
    )

    authorized_user_id = db.execute(
        statement
    ).scalar_one_or_none()

    if authorized_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes privilegios de administrador de plataforma.",
        )

    return current_user


def require_clinic_permission(
    resource: str,
    action: str,
) -> Callable:
    """
    Genera una dependencia que exige un permiso
    específico dentro de una clínica.

    Debe utilizarse en rutas que tengan un parámetro
    de ruta llamado clinic_id.
    """

    normalized_resource = resource.strip().lower()
    normalized_action = action.strip().lower()

    if not normalized_resource or not normalized_action:
        raise ValueError(
            "El recurso y la acción del permiso son obligatorios."
        )

    def permission_dependency(
        clinic_id: int = Path(..., gt=0),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> User:

        statement = (
            select(UserClinicRole.user_id)
            .select_from(UserClinicRole)
            .join(
                UserClinic,
                and_(
                    UserClinic.user_id == UserClinicRole.user_id,
                    UserClinic.clinic_id == UserClinicRole.clinic_id,
                ),
            )
            .join(
                Role,
                Role.id == UserClinicRole.role_id,
            )
            .join(
                RolePermission,
                RolePermission.role_id == Role.id,
            )
            .join(
                Permission,
                Permission.id == RolePermission.permission_id,
            )
            .where(
                and_(
                    UserClinicRole.user_id == current_user.id,
                    UserClinicRole.clinic_id == clinic_id,
                    Role.is_active.is_(True),
                    or_(
                        and_(
                            Role.is_system.is_(True),
                            Role.clinic_id.is_(None),
                        ),
                        and_(
                            Role.is_system.is_(False),
                            Role.clinic_id == clinic_id,
                        ),
                    ),
                    Permission.is_active.is_(True),
                    Permission.resource == normalized_resource,
                    Permission.action == normalized_action,
                )
            )
            .limit(1)
        )

        authorized_user_id = db.execute(
            statement
        ).scalar_one_or_none()

        if authorized_user_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "No tienes permisos para realizar esta "
                    "operación en la clínica indicada."
                ),
            )

        return current_user

    return permission_dependency
