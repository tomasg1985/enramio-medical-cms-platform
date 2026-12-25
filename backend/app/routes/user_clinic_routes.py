
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.user_clinic_schema import (
    UserClinicCreate,
    UserClinicResponse,
)

from app.services.user_clinic_service import create_user_clinic

from app.core.exceptions import (
    UserNotFoundError,
    UserInactiveError,
    ClinicNotFoundError,
    UserClinicAlreadyAssociatedError,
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
            resource="user_clinic",
            action="create",
        )
    ),
):
    try:
        user_clinic = create_user_clinic(
            db=db,
            user_id=user_clinic_data.user_id,
            clinic_id=clinic_id,
        )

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

    return user_clinic
