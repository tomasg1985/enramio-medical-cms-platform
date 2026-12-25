
from pydantic import BaseModel, ConfigDict, Field


class UserClinicCreate(BaseModel):
    user_id: int = Field(gt=0)


class UserClinicResponse(BaseModel):
    user_id: int
    clinic_id: int

    model_config = ConfigDict(from_attributes=True)
