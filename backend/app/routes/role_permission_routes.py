
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.role_permission_schema import (
    RolePermissionCreate,
    RolePermissionResponse,
)

from app.services.role_permission_service import (
    create_role_permission,
    get_role_permissions,
    delete_role_permission,
)

from app.core.exceptions import (
    RolePermissionAlreadyAssociatedError,
)


router = APIRouter(
    prefix="/role-permission",
    tags=["Role Permission"],
)


@router.post(
    "/",
    response_model=RolePermissionResponse,
    status_code=201,
)
def create_role_permission_endpoint(
    role_permission_data: RolePermissionCreate,
    db: Session = Depends(get_db),
):

    try:
        role_permission = create_role_permission(
            db=db,
            role_id=role_permission_data.role_id,
            permission_id=role_permission_data.permission_id,
            clinic_id=role_permission_data.clinic_id,
        )

    except RolePermissionAlreadyAssociatedError:
        raise HTTPException(
            status_code=409,
            detail="El permiso ya está asociado al rol.",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )

    if role_permission is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el rol, el permiso o la clínica indicada.",
        )

    return role_permission


@router.get(
    "/roles/{role_id}/clinics/{clinic_id}",
    response_model=list[RolePermissionResponse],
)
def get_role_permissions_endpoint(
    role_id: int,
    clinic_id: int,
    db: Session = Depends(get_db),
):

    try:
        role_permissions = get_role_permissions(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )

    if role_permissions is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el rol o la clínica indicada.",
        )

    return role_permissions


@router.delete(
    "/roles/{role_id}/permissions/{permission_id}/clinics/{clinic_id}",
    status_code=204,
)
def delete_role_permission_endpoint(
    role_id: int,
    permission_id: int,
    clinic_id: int,
    db: Session = Depends(get_db),
):

    try:
        deleted = delete_role_permission(
            db=db,
            role_id=role_id,
            permission_id=permission_id,
            clinic_id=clinic_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el rol, la clínica o la asociación indicada.",
        )

    return None
