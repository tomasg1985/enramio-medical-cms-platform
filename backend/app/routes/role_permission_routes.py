
from fastapi import APIRouter, Depends, HTTPException, status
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

from app.security.dependencies import require_clinic_permission

from app.core.exceptions import (
    ClinicNotFoundError,
    RoleNotFoundError,
    RoleNotAuthorizedError,
    RolePermissionAlreadyAssociatedError,
    RolePermissionNotFoundError,
    PermissionNotFoundError,
    PermissionInactiveError,
)


router = APIRouter(
    prefix="/role-permission",
    tags=["Role Permission"],
)


@router.post(
    "/clinics/{clinic_id}",
    response_model=RolePermissionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_role_permission_endpoint(
    clinic_id: int,
    role_permission_data: RolePermissionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    try:
        return create_role_permission(
            db=db,
            role_id=role_permission_data.role_id,
            permission_id=role_permission_data.permission_id,
            clinic_id=clinic_id,
            actor_user_id=current_user.id
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except RoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el rol indicado.",
        )

    except PermissionNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el permiso indicado.",
        )

    except PermissionInactiveError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede asignar un permiso inactivo.",
        )

    except RoleNotAuthorizedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No está permitido modificar este rol o asignarle este permiso.",
        )

    except RolePermissionAlreadyAssociatedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El permiso ya está asociado al rol.",
        )


@router.get(
    "/roles/{role_id}/clinics/{clinic_id}",
    response_model=list[RolePermissionResponse],
)
def get_role_permissions_endpoint(
    role_id: int,
    clinic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    try:
        return get_role_permissions(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except RoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el rol indicado.",
        )

    except RoleNotAuthorizedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El rol no pertenece al ámbito de la clínica indicada.",
        )


@router.delete(
    "/roles/{role_id}/permissions/{permission_id}/clinics/{clinic_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_role_permission_endpoint(
    role_id: int,
    permission_id: int,
    clinic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    try:
        delete_role_permission(
            db=db,
            role_id=role_id,
            permission_id=permission_id,
            clinic_id=clinic_id,
            actor_user_id=current_user.id
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except RoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el rol indicado.",
        )

    except RoleNotAuthorizedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No está permitido modificar este rol.",
        )

    except RolePermissionNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la asociación entre el rol y el permiso.",
        )

    return None
