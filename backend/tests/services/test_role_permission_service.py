
import pytest

from app.models.tenant_model import Tenant
from app.models.clinic_model import Clinic
from app.models.user_model import User
from app.models.role_model import Role
from app.models.permission_model import Permission
from app.models.role_permission_model import RolePermission

from app.core.exceptions import RoleNotAuthorizedError
from app.services.role_permission_service import (
    create_role_permission,
    delete_role_permission,
)


def create_role_permission_context(db_session):
    tenant = Tenant(
        name="Tenant reserved permission test",
        status="active",
    )
    db_session.add(tenant)
    db_session.flush()

    clinic = Clinic(
        name="Clinic reserved permission test",
        tenant_id=tenant.id,
    )
    db_session.add(clinic)
    db_session.flush()

    actor = User(
        email=f"reserved-permission-{clinic.id}@service.test",
        is_active=True,
    )
    db_session.add(actor)
    db_session.flush()

    role = Role(
        name="CUSTOM_ROLE",
        description="Custom clinic role",
        is_active=True,
        is_system=False,
        clinic_id=clinic.id,
    )
    db_session.add(role)
    db_session.flush()

    permission = Permission(
        name="clinic:manage",
        description="Reserved clinic management permission",
        resource="clinic",
        action="manage",
        is_active=True,
    )
    db_session.add(permission)
    db_session.flush()

    return clinic, actor, role, permission


def test_create_rejects_reserved_clinic_manage_permission(db_session):
    clinic, actor, role, permission = create_role_permission_context(
        db_session
    )

    with pytest.raises(RoleNotAuthorizedError):
        create_role_permission(
            db=db_session,
            role_id=role.id,
            permission_id=permission.id,
            clinic_id=clinic.id,
            actor_user_id=actor.id,
        )


def test_delete_rejects_reserved_clinic_manage_permission(db_session):
    clinic, actor, role, permission = create_role_permission_context(
        db_session
    )
    db_session.add(
        RolePermission(
            role_id=role.id,
            permission_id=permission.id,
        )
    )
    db_session.flush()

    with pytest.raises(RoleNotAuthorizedError):
        delete_role_permission(
            db=db_session,
            role_id=role.id,
            permission_id=permission.id,
            clinic_id=clinic.id,
            actor_user_id=actor.id,
        )
