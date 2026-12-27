
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.permission_schema import (
    PermissionCreate,
    PermissionResponse,
    PermissionUpdate,
)

from app.services.permission_service import (
    create_permission,
    get_permission,
    get_permissions,
    update_permission,
    deactivate_permission,
)

from app.core.exceptions import (
    PermissionNotFoundError,
    PermissionAlreadyExistsError,
)

from app.security.dependencies import (
    get_current_user,
    require_platform_superadmin,
)


router = APIRouter(
    prefix="/permissions",
    tags=["Permissions"],
)


@router.post(
    "/",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_permission_endpoint(
    permission_data: PermissionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_platform_superadmin),
):
    try:
        permission = create_permission(
            db=db,
            name=permission_data.name,
            description=permission_data.description,
            resource=permission_data.resource,
            action=permission_data.action,
            actor_user_id=current_user.id,
        )

    except PermissionAlreadyExistsError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )

    return permission


@router.get(
    "/",
    response_model=list[PermissionResponse],
)
def get_permissions_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return get_permissions(db=db)


@router.get(
    "/{permission_id}",
    response_model=PermissionResponse,
    responses={
        404: {
            "description": "No se encontró el permiso solicitado.",
        }
    },
)
def get_permission_endpoint(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return get_permission(
            db=db,
            permission_id=permission_id,
        )

    except PermissionNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )


@router.put(
    "/{permission_id}",
    response_model=PermissionResponse,
    responses={
        404: {
            "description": "No se encontró el permiso solicitado.",
        },
        422: {
            "description": "Los datos proporcionados no son válidos.",
        },
    },
)

def update_permission_endpoint(
    permission_id: int,
    permission_data: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_platform_superadmin),
):
    update_data = permission_data.model_dump(
        exclude_unset=True,
    )

    try:
        permission = update_permission(
            db=db,
            permission_id=permission_id,
            permission_data=update_data,
            actor_user_id=current_user.id,
        )

        return permission

    except PermissionNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )


@router.delete(
    "/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {
            "description": "No se encontró el permiso solicitado.",
        },
        422: {
            "description": "No se puede desactivar el permiso solicitado.",
        },
    },
)
def deactivate_permission_endpoint(
    permission_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_platform_superadmin),
):
    try:
        deactivate_permission(
            db=db,
            permission_id=permission_id,
            actor_user_id=current_user.id,
        )

    except PermissionNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )
