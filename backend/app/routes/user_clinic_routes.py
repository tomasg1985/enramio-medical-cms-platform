
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.user_clinic_schema import (
    UserClinicCreate,
    UserClinicResponse,
)

from app.services.user_clinic_service import (
    create_user_clinic,
    delete_user_clinic,
)

from app.core.exceptions import (
    UserNotFoundError,
    UserInactiveError,
    ClinicNotFoundError,
    UserClinicAlreadyAssociatedError,
    UserClinicNotFoundError,
    LastClinicGeneralAdminError,
)

from app.security.dependencies import require_clinic_permission


router = APIRouter(
    prefix="/user-clinic",
    tags=["User Clinic"],
)


@router.post(
    "/clinics/{clinic_id}/users",
    response_model=UserClinicResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user_clinic_endpoint(
    clinic_id: int,
    user_clinic_data: UserClinicCreate,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="user_clinics",
            action="assign",
        )
    ),
):
    try:
        user_clinic = create_user_clinic(
            db=db,
            user_id=user_clinic_data.user_id,
            clinic_id=clinic_id,
            actor_user_id=current_user.id,
        )

        return user_clinic

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el usuario indicado.",
        )

    except UserInactiveError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede asociar un usuario inactivo.",
        )

    except ClinicNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la clínica indicada.",
        )

    except UserClinicAlreadyAssociatedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya está asociado a esta clínica.",
        )


@router.delete(
    "/clinics/{clinic_id}/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user_clinic_endpoint(
    clinic_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_clinic_permission(
            resource="user_clinics",
            action="remove",
        )
    ),
):
    try:
        delete_user_clinic(
            db=db,
            user_id=user_id,
            clinic_id=clinic_id,
            actor_user_id=current_user.id,
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT,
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

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el usuario indicado.",
        )

    except LastClinicGeneralAdminError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "No se puede eliminar la membresía porque "
                "el usuario es el último administrador general "
                "activo de la clínica."
            ),
        )
