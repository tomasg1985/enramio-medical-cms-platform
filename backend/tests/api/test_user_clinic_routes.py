
from app.database import get_db
from app.main import app

from app.models.tenant_model import Tenant
from app.models.clinic_model import Clinic
from app.models.user_model import User
from app.models.role_model import Role
from app.models.permission_model import Permission
from app.models.role_permission_model import RolePermission
from app.models.user_clinic_model import UserClinic

from app.security.jwt_handler import create_access_token


def create_membership_test_data(client, include_permissions=True):
    dependency = app.dependency_overrides[get_db]
    db_generator = dependency()
    db = next(db_generator)

    try:
        tenant = Tenant(
            name="Tenant user-clinic API",
            status="active",
        )
        db.add(tenant)
        db.flush()

        clinic = Clinic(
            name="Clinic user-clinic API",
            tenant_id=tenant.id,
        )
        db.add(clinic)
        db.flush()

        actor = User(
            email=f"membership-actor-{clinic.id}@api.test",
            is_active=True,
        )
        target = User(
            email=f"membership-target-{clinic.id}@api.test",
            is_active=True,
        )
        db.add_all([actor, target])
        db.flush()

        db.add(
            UserClinic(
                user_id=actor.id,
                clinic_id=clinic.id,
            )
        )

        actor_role = Role(
            name="MEMBERSHIP_ACTOR_ROLE",
            description="Role for membership API actor",
            is_active=True,
            is_system=False,
            clinic_id=clinic.id,
        )
        db.add(actor_role)
        db.flush()

        from app.models.user_clinic_role_model import UserClinicRole
        db.add(
            UserClinicRole(
                user_id=actor.id,
                clinic_id=clinic.id,
                role_id=actor_role.id,
            )
        )

        if include_permissions:
            for action in ("assign", "remove"):
                permission = Permission(
                    name=f"user_clinics:{action}",
                    description=f"Permission to {action} clinic membership",
                    resource="user_clinics",
                    action=action,
                    is_active=True,
                )
                db.add(permission)
                db.flush()
                db.add(
                    RolePermission(
                        role_id=actor_role.id,
                        permission_id=permission.id,
                    )
                )

        db.commit()

        return {
            "clinic_id": clinic.id,
            "actor_id": actor.id,
            "target_id": target.id,
            "token": create_access_token(actor.id),
        }

    finally:
        db.close()
        db_generator.close()


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_user_clinic_create_success(client):
    data = create_membership_test_data(client)

    response = client.post(
        f"/user-clinic/clinics/{data['clinic_id']}/users",
        json={"user_id": data["target_id"]},
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 201
    result = response.json()
    assert result["user_id"] == data["target_id"]
    assert result["clinic_id"] == data["clinic_id"]


def test_user_clinic_create_requires_permission(client):
    data = create_membership_test_data(client, include_permissions=False)

    response = client.post(
        f"/user-clinic/clinics/{data['clinic_id']}/users",
        json={"user_id": data["target_id"]},
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 403


def test_user_clinic_delete_success(client):
    data = create_membership_test_data(client)

    create_response = client.post(
        f"/user-clinic/clinics/{data['clinic_id']}/users",
        json={"user_id": data["target_id"]},
        headers=auth_headers(data["token"]),
    )
    assert create_response.status_code == 201

    response = client.delete(
        f"/user-clinic/clinics/{data['clinic_id']}/users/{data['target_id']}",
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 204
    assert response.content == b""


def test_user_clinic_delete_requires_permission(client):
    data = create_membership_test_data(client, include_permissions=False)

    response = client.delete(
        f"/user-clinic/clinics/{data['clinic_id']}/users/{data['target_id']}",
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 403
