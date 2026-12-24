
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.user_clinic_role_schema import (
    UserClinicRoleCreate,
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
)


router = APIRouter(
    prefix="/user_clinic_roles",
    tags=["User Clinic Roles"],
)


@router.post(
    "/",
    response_model=UserClinicRoleResponse,
    status_code=201,
)
def create_user_clinic_role_endpoint(
    user_clinic_role_data: UserClinicRoleCreate,
    db: Session = Depends(get_db),
):
    try:
        user_clinic_role = create_user_clinic_role(
            db=db,
            user_id=user_clinic_role_data.user_id,
            clinic_id=user_clinic_role_data.clinic_id,
            role_id=user_clinic_role_data.role_id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el usuario indicado.",
        )

    except UserInactiveError:
        raise HTTPException(
            status_code=409,
            detail="No se puede asignar un rol a un usuario inactivo.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="El usuario no está asociado a esta clínica.",
        )

    except RoleNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el rol indicado.",
        )

    except RoleInactiveError:
        raise HTTPException(
            status_code=409,
            detail="No se puede asignar un rol inactivo.",
        )

    except RoleNotAuthorizedError:
        raise HTTPException(
            status_code=403,
            detail="El rol no puede asignarse en esta clínica.",
        )

    except UserClinicRoleAlreadyAssociatedError:
        raise HTTPException(
            status_code=409,
            detail="El usuario ya tiene asignado este rol en la clínica.",
        )

    if user_clinic_role is None:
        raise HTTPException(
            status_code=404,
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
):
    try:
        user_clinic_roles = get_user_clinic_roles(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el usuario indicado.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicNotFoundError:
        raise HTTPException(
            status_code=404,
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
):
    try:
        user_clinic_roles = get_clinic_user_roles(
            db=db,
            clinic_id=clinic_id,
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la clínica indicada.",
        )

    return user_clinic_roles


@router.delete(
    "/users/{user_id}/clinics/{clinic_id}/roles/{role_id}",
    status_code=204,
)
def delete_user_clinic_role_endpoint(
    user_id: int,
    clinic_id: int,
    role_id: int,
    db: Session = Depends(get_db),
):
    try:
        deleted = delete_user_clinic_role(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
            role_id=role_id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el usuario indicado.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicRoleNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la asignación de rol indicada.",
        )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la asignación de rol indicada.",
        )

    return None
