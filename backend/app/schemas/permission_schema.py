
from datetime import datetime

from pydantic import BaseModel, ConfigDict, model_validator

from app.core.rbac_permissions import is_supported_permission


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

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_catalog_pair(self):
        self.resource = self.resource.strip().lower()
        self.action = self.action.strip().lower()
        if not is_supported_permission(self.resource, self.action):
            raise ValueError(
                f"El permiso '{self.resource}:{self.action}' no pertenece al catálogo oficial."
            )
        return self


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
