from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class RoleSummary(BaseModel):
    id: int
    name: str
    description: str

    model_config = ConfigDict(from_attributes=True)


class RoleCreate(BaseModel):
    name: str
    description: str

    model_config = ConfigDict(extra="forbid")


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

    model_config = ConfigDict(extra="forbid")


class RoleResponse(BaseModel):
    id: int
    name: str
    description: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    is_system: bool
    clinic_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)