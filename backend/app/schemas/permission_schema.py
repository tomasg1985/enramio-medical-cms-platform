
from datetime import datetime

from pydantic import BaseModel, ConfigDict, model_validator\n\nfrom app.core.rbac_permissions import is_supported_permission


class PermissionSummary(BaseModel):
    id: int
    name: str
    description: str
    resource: str
    action: str

    model_config = ConfigDict(
        from_attributes=True,
    )


class PermissionCreate(BaseModel):
    name: str
    description: str
    resource: str
    action: str

    model_config = ConfigDict(
        extra="forbid",
    )


class PermissionUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None

    model_config = ConfigDict(
        extra="forbid",
    )


class PermissionResponse(BaseModel):
    id: int
    name: str
    description: str
    resource: str
    action: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
