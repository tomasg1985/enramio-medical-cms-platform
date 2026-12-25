
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.role_schema import (
    RoleCreate,
    RoleResponse,
    RoleUpdate,
)

from app.services.role_service import (
    create_role,
    get_role,
    get_roles,
    update_role,
    deactivate_role,
    activate_role,
)

from app.security.dependencies import require_clinic_permission


router = APIRouter(
    prefix="/clinics/{clinic_id}/roles",
    tags=["Roles"],
)


@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_role_endpoint(
    clinic_id: int,
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    try:
        role = create_role(
            db=db,
            name=role_data.name,
            description=role_data.description,
            clinic_id=clinic_id,
            actor_user_id=current_user.id,
        )

        return role

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )


@router.get(
    "/",
    response_model=list[RoleResponse],
)
def get_roles_endpoint(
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
        return get_roles(
            db=db,
            clinic_id=clinic_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )


@router.get(
    "/{role_id}",
    response_model=RoleResponse,
    responses={
        404: {
            "description": "No se encontró el rol solicitado.",
        }
    },
)
def get_role_endpoint(
    clinic_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    role = get_role(
        db=db,
        role_id=role_id,
        clinic_id=clinic_id,
    )

    if role is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el rol solicitado.",
        )

    return role


@router.put(
    "/{role_id}",
    response_model=RoleResponse,
    responses={
        404: {
            "description": "No se encontró el rol solicitado.",
        },
        422: {
            "description": "Los datos proporcionados no son válidos.",
        },
    },
)
def update_role_endpoint(
    clinic_id: int,
    role_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    update_data = role_data.model_dump(
        exclude_unset=True,
    )

    try:
        role = update_role(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
            name=update_data.get("name"),
            description=update_data.get("description"),
            actor_user_id=current_user.id,
        )

        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró el rol solicitado.",
            )

        return role

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )


@router.post(
    "/{role_id}/activate",
    response_model=RoleResponse,
    responses={
        404: {
            "description": "No se encontró el rol solicitado.",
        },
        422: {
            "description": "No se puede activar el rol solicitado.",
        },
    },
)
def activate_role_endpoint(
    clinic_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    try:
        role = activate_role(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
            actor_user_id=current_user.id,
        )

        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró el rol solicitado.",
            )

        return role

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {
            "description": "No se encontró el rol solicitado.",
        },
        422: {
            "description": "No se puede desactivar el rol solicitado.",
        },
    },
)
def deactivate_role_endpoint(
    clinic_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="clinic",
            action="manage",
        )
    ),
):
    try:
        role = deactivate_role(
            db=db,
            role_id=role_id,
            clinic_id=clinic_id,
            actor_user_id=current_user.id,
        )

        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró el rol solicitado.",
            )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )
