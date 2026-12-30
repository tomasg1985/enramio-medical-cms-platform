
import pytest

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.models.tenant_model import Tenant
from app.models.clinic_model import Clinic
from app.models.user_model import User
from app.models.role_model import Role
from app.models.permission_model import Permission
from app.models.role_permission_model import RolePermission
from app.models.user_clinic_model import UserClinic
from app.models.user_clinic_role_model import UserClinicRole
from app.models.user_role_model import UserRole

from app.security.dependencies import (
    get_current_user,
    require_platform_superadmin,
    require_clinic_permission,
)

from app.security.jwt_handler import create_access_token


def create_user(db, email="rbac@test.com", active=True):
    user = User(email=email, is_active=active)
    db.add(user)
    db.flush()
    return user


def create_clinic(db, name="Clinic test"):
    tenant = Tenant(name=f"Tenant {name}", status="active")
    db.add(tenant)
    db.flush()

    clinic = Clinic(name=name, tenant_id=tenant.id)
    db.add(clinic)
    db.flush()

    return clinic


def create_role(
    db,
    name,
    clinic_id=None,
    is_system=False,
    active=True,
):
    role = Role(
        name=name,
        description=f"Role {name}",
        is_active=active,
        is_system=is_system,
        clinic_id=clinic_id,
    )
    db.add(role)
    db.flush()
    return role


def create_permission(db, resource="user_clinic_roles", action="read"):
    permission = Permission(
        name=f"{resource}:{action}",
        description="RBAC test permission",
        resource=resource,
        action=action,
        is_active=True,
    )
    db.add(permission)
    db.flush()
    return permission


def assign_clinic_role(db, user, clinic, role):
    db.add(
        UserClinic(
            user_id=user.id,
            clinic_id=clinic.id,
        )
    )

    assignment = UserClinicRole(
        user_id=user.id,
        clinic_id=clinic.id,
        role_id=role.id,
    )

    db.add(assignment)
    db.flush()

    return assignment


def assign_permission(db, role, permission):
    db.add(
        RolePermission(
            role_id=role.id,
            permission_id=permission.id,
        )
    )
    db.flush()


def test_get_current_user_rejects_invalid_token(db_session):
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid-token",
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(
            credentials=credentials,
            db=db_session,
        )

    assert exc.value.status_code == 401


def test_get_current_user_rejects_inactive_user(db_session):
    user = create_user(
        db_session,
        active=False,
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token(user.id),
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(
            credentials=credentials,
            db=db_session,
        )

    assert exc.value.status_code == 401


def test_get_current_user_accepts_active_user(db_session):
    user = create_user(db_session)

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token(user.id),
    )

    result = get_current_user(
        credentials=credentials,
        db=db_session,
    )

    assert result.id == user.id


def test_platform_superadmin_accepts_global_system_role(db_session):
    user = create_user(db_session)

    role = create_role(
        db_session,
        name="PLATFORM_SUPERADMIN",
        is_system=True,
    )

    db_session.add(
        UserRole(
            user_id=user.id,
            role_id=role.id,
        )
    )
    db_session.flush()

    result = require_platform_superadmin(
        current_user=user,
        db=db_session,
    )

    assert result.id == user.id


def test_platform_superadmin_rejects_user_without_role(db_session):
    user = create_user(db_session)

    with pytest.raises(HTTPException) as exc:
        require_platform_superadmin(
            current_user=user,
            db=db_session,
        )

    assert exc.value.status_code == 403


def test_clinic_permission_accepts_general_admin(db_session):
    user = create_user(db_session)
    clinic = create_clinic(db_session)

    role = create_role(
        db_session,
        name="CLINIC_GENERAL_ADMIN",
        is_system=True,
    )

    permission = create_permission(db_session)

    assign_clinic_role(db_session, user, clinic, role)
    assign_permission(db_session, role, permission)

    dependency = require_clinic_permission(
        resource="user_clinic_roles",
        action="read",
    )

    result = dependency(
        clinic_id=clinic.id,
        db=db_session,
        current_user=user,
    )

    assert result.id == user.id


def test_clinic_permission_rejects_platform_superadmin(db_session):
    user = create_user(db_session)
    clinic = create_clinic(db_session)

    role = create_role(
        db_session,
        name="PLATFORM_SUPERADMIN",
        is_system=True,
    )

    permission = create_permission(db_session)

    assign_clinic_role(db_session, user, clinic, role)
    assign_permission(db_session, role, permission)

    dependency = require_clinic_permission(
        resource="user_clinic_roles",
        action="read",
    )

    with pytest.raises(HTTPException) as exc:
        dependency(
            clinic_id=clinic.id,
            db=db_session,
            current_user=user,
        )

    assert exc.value.status_code == 403


def test_clinic_permission_rejects_custom_role_from_another_clinic(
    db_session,
):
    user = create_user(db_session)

    clinic_a = create_clinic(db_session, "Clinic A")
    clinic_b = create_clinic(db_session, "Clinic B")

    role = create_role(
        db_session,
        name="CUSTOM_ROLE",
        clinic_id=clinic_b.id,
    )

    permission = create_permission(db_session)

    assign_clinic_role(db_session, user, clinic_a, role)
    assign_permission(db_session, role, permission)

    dependency = require_clinic_permission(
        resource="user_clinic_roles",
        action="read",
    )

    with pytest.raises(HTTPException) as exc:
        dependency(
            clinic_id=clinic_a.id,
            db=db_session,
            current_user=user,
        )

    assert exc.value.status_code == 403


def test_clinic_permission_rejects_inactive_permission(db_session):
    user = create_user(db_session)
    clinic = create_clinic(db_session)

    role = create_role(
        db_session,
        name="CLINIC_GENERAL_ADMIN",
        is_system=True,
    )

    permission = create_permission(db_session)
    permission.is_active = False

    assign_clinic_role(db_session, user, clinic, role)
    assign_permission(db_session, role, permission)

    dependency = require_clinic_permission(
        resource="user_clinic_roles",
        action="read",
    )

    with pytest.raises(HTTPException) as exc:
        dependency(
            clinic_id=clinic.id,
            db=db_session,
            current_user=user,
        )

    assert exc.value.status_code == 403
