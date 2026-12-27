
import pytest

from sqlalchemy import select

from app.models.tenant_model import Tenant
from app.models.clinic_model import Clinic
from app.models.user_model import User
from app.models.role_model import Role
from app.models.user_clinic_model import UserClinic
from app.models.user_clinic_role_model import UserClinicRole
from app.models.audit_logs_model import AuditLog

from app.core.exceptions import (
    UserInactiveError,
    RoleNotAuthorizedError,
    UserClinicRoleAlreadyAssociatedError,
    LastClinicGeneralAdminError,
)

from app.services.user_clinic_role_service import (
    create_user_clinic_role,
    delete_user_clinic_role,
)


def create_base(db):
    tenant = Tenant(
        name="Tenant service test",
        status="active",
    )
    db.add(tenant)
    db.flush()

    clinic = Clinic(
        name="Clinic service test",
        tenant_id=tenant.id,
    )
    db.add(clinic)
    db.flush()

    user = User(
        email=f"user{clinic.id}@service.test",
        is_active=True,
    )
    db.add(user)
    db.flush()

    db.add(
        UserClinic(
            user_id=user.id,
            clinic_id=clinic.id,
        )
    )

    role = Role(
        name="CUSTOM_ROLE",
        description="Custom test role",
        is_active=True,
        is_system=False,
        clinic_id=clinic.id,
    )
    db.add(role)
    db.flush()

    db.flush()

    return tenant, clinic, user, role


def test_create_user_clinic_role_success(db_session):
    tenant, clinic, user, role = create_base(db_session)

    result = create_user_clinic_role(
        db=db_session,
        user_id=user.id,
        clinic_id=clinic.id,
        role_id=role.id,
        actor_user_id=user.id,
    )

    assert result.user_id == user.id
    assert result.clinic_id == clinic.id
    assert result.role_id == role.id

    audit = db_session.scalar(
        select(AuditLog).where(
            AuditLog.resource_type == "user_clinic_role",
            AuditLog.resource_id == f"{user.id}:{clinic.id}:{role.id}",
        )
    )

    assert audit is not None
    assert audit.action == "USER_CLINIC_ROLE_ASSIGNED"


def test_create_rejects_inactive_user(db_session):
    tenant, clinic, user, role = create_base(db_session)

    user.is_active = False
    db_session.flush()

    with pytest.raises(UserInactiveError):
        create_user_clinic_role(
            db=db_session,
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=role.id,
            actor_user_id=user.id,
        )


def test_create_rejects_platform_superadmin_role(db_session):
    tenant, clinic, user, role = create_base(db_session)

    platform_role = Role(
        name="PLATFORM_SUPERADMIN",
        description="Platform administrator",
        is_active=True,
        is_system=True,
        clinic_id=None,
    )

    db_session.add(platform_role)
    db_session.flush()

    with pytest.raises(RoleNotAuthorizedError):
        create_user_clinic_role(
            db=db_session,
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=platform_role.id,
            actor_user_id=user.id,
        )


def test_create_rejects_role_from_another_clinic(db_session):
    tenant, clinic_a, user, role = create_base(db_session)

    clinic_b = Clinic(
        name="Clinic B",
        tenant_id=tenant.id,
    )
    db_session.add(clinic_b)
    db_session.flush()

    other_role = Role(
        name="OTHER_CLINIC_ROLE",
        description="Role from another clinic",
        is_active=True,
        is_system=False,
        clinic_id=clinic_b.id,
    )

    db_session.add(other_role)
    db_session.flush()

    with pytest.raises(RoleNotAuthorizedError):
        create_user_clinic_role(
            db=db_session,
            user_id=user.id,
            clinic_id=clinic_a.id,
            role_id=other_role.id,
            actor_user_id=user.id,
        )


def test_create_rejects_duplicate_assignment(db_session):
    tenant, clinic, user, role = create_base(db_session)

    create_user_clinic_role(
        db=db_session,
        user_id=user.id,
        clinic_id=clinic.id,
        role_id=role.id,
        actor_user_id=user.id,
    )

    with pytest.raises(UserClinicRoleAlreadyAssociatedError):
        create_user_clinic_role(
            db=db_session,
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=role.id,
            actor_user_id=user.id,
        )


def test_delete_rejects_last_general_admin(db_session):
    tenant, clinic, user, role = create_base(db_session)

    admin_role = Role(
        name="CLINIC_GENERAL_ADMIN",
        description="Clinic general administrator",
        is_active=True,
        is_system=True,
        clinic_id=None,
    )
    db_session.add(admin_role)
    db_session.flush()

    db_session.add(
        UserClinicRole(
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=admin_role.id,
        )
    )
    db_session.flush()

    with pytest.raises(LastClinicGeneralAdminError):
        delete_user_clinic_role(
            db=db_session,
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=admin_role.id,
            actor_user_id=user.id,
        )


def test_delete_custom_role_success(db_session):
    tenant, clinic, user, role = create_base(db_session)

    db_session.add(
        UserClinicRole(
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=role.id,
        )
    )
    db_session.flush()

    result = delete_user_clinic_role(
        db=db_session,
        user_id=user.id,
        clinic_id=clinic.id,
        role_id=role.id,
        actor_user_id=user.id,
    )

    assert result is True

    assignment = db_session.scalar(
        select(UserClinicRole).where(
            UserClinicRole.user_id == user.id,
            UserClinicRole.clinic_id == clinic.id,
            UserClinicRole.role_id == role.id,
        )
    )

    assert assignment is None


def test_create_rolls_back_when_audit_fails(
    db_session,
    monkeypatch,
):
    tenant, clinic, user, role = create_base(db_session)

    def fail_audit(*args, **kwargs):
        raise RuntimeError("Audit failure")

    monkeypatch.setattr(
        "app.services.user_clinic_role_service.create_audit_log",
        fail_audit,
    )

    with pytest.raises(RuntimeError):
        create_user_clinic_role(
            db=db_session,
            user_id=user.id,
            clinic_id=clinic.id,
            role_id=role.id,
            actor_user_id=user.id,
        )

    db_session.expire_all()

    assignment = db_session.scalar(
        select(UserClinicRole).where(
            UserClinicRole.user_id == user.id,
            UserClinicRole.clinic_id == clinic.id,
            UserClinicRole.role_id == role.id,
        )
    )

    assert assignment is None
