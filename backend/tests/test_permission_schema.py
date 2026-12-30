import pytest
from pydantic import ValidationError

from app.core.rbac_permissions import is_supported_permission
from app.schemas.permission_schema import PermissionCreate


@pytest.mark.parametrize(("resource", "action"), [
    ("user_clinics", "assign"),
    ("user_clinics", "remove"),
    ("user_clinic_roles", "read"),
    ("user_clinic_roles", "assign"),
    ("user_clinic_roles", "remove"),
    ("medical_records", "read"),
    ("tenants", "create"),
    ("system_logs", "read"),
])
def test_official_permission_catalog_accepts_pairs(resource, action):
    assert is_supported_permission(resource, action)
    result = PermissionCreate(
        name=f"{resource}:{action}",
        description="Permission test",
        resource=resource,
        action=action,
    )
    assert (result.resource, result.action) == (resource, action)


@pytest.mark.parametrize(("resource", "action"), [
    ("user_clinic", "create"),
    ("user_clinic_role", "delete"),
    ("patients", "export"),
    ("unknown_resource", "read"),
])
def test_permission_schema_rejects_pairs_outside_catalog(resource, action):
    with pytest.raises(ValidationError):
        PermissionCreate(
            name="Invalid permission",
            description="Permission test",
            resource=resource,
            action=action,
        )


def test_permission_schema_normalizes_case_and_whitespace():
    result = PermissionCreate(
        name="Assign membership",
        description="Permission test",
        resource=" USER_CLINICS ",
        action=" ASSIGN ",
    )
    assert result.resource == "user_clinics"
    assert result.action == "assign"
