
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.user_clinic_role_schema import (
    UserClinicRoleResponse,
)

from app.services.user_clinic_role_service import (
    create_user_clinic_role,
    get_clinic_user_roles,
    get_user_clinic_roles,
    delete_user_clinic_role,
)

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

from app.security.dependencies import require_clinic_permission


router = APIRouter(
    prefix="/user_clinic_roles",
    tags=["User Clinic Roles"],
)


@router.post(
    "/clinics/{clinic_id}/users/{user_id}/roles/{role_id}",
    response_model=UserClinicRoleResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user_clinic_role_endpoint(
    clinic_id: int,
    user_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="user_clinic_roles",
            action="assign",
        )
    ),
):
    try:
        user_clinic_role = create_user_clinic_role(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
            actor_user_id=current_user.id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el usuario indicado.",
        )

    except UserInactiveError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede asignar un rol a un usuario inactivo.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no está asociado a esta clínica.",
        )

    except RoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el rol indicado.",
        )

    except RoleInactiveError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede asignar un rol inactivo.",
        )

    except RoleNotAuthorizedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El rol no puede asignarse en esta clínica.",
        )

    except UserClinicRoleAlreadyAssociatedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya tiene asignado este rol en la clínica.",
        )

    if user_clinic_role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se pudo completar la asignación.",
        )

    return user_clinic_role


@router.get(
    "/users/{user_id}/clinics/{clinic_id}",
    response_model=list[UserClinicRoleResponse],
)
def get_user_clinic_roles_endpoint(
    user_id: int,
    clinic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="user_clinic_roles",
            action="read",
        )
    ),
):
    try:
        user_clinic_roles = get_user_clinic_roles(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el usuario indicado.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no está asociado a esta clínica.",
        )

    return user_clinic_roles


@router.get(
    "/clinics/{clinic_id}",
    response_model=list[UserClinicRoleResponse],
)
def get_clinic_user_roles_endpoint(
    clinic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="user_clinic_roles",
            action="read",
        )
    ),
):
    try:
        user_clinic_roles = get_clinic_user_roles(
            db=db,
            clinic_id=clinic_id,
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    return user_clinic_roles


@router.delete(
    "/users/{user_id}/clinics/{clinic_id}/roles/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user_clinic_role_endpoint(
    user_id: int,
    clinic_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="user_clinic_roles",
            action="remove",
        )
    ),
):
    try:
        deleted = delete_user_clinic_role(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
            actor_user_id=current_user.id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el usuario indicado.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no está asociado a esta clínica.",
        )

    except UserClinicRoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la asignación de rol indicada.",
        )

    except LastClinicGeneralAdminError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "No se puede eliminar el último "
                "Administrador General activo de la clínica."
            ),
        )

    except RoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el rol indicado.",
        )

    except RoleNotAuthorizedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El rol no puede retirarse en esta clínica.",
        )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la asignación de rol indicada.",
        )


    return None
