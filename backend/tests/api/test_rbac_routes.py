
from app.database import get_db
from app.main import app

from app.models.tenant_model import Tenant
from app.models.clinic_model import Clinic
from app.models.user_model import User
from app.models.role_model import Role
from app.models.permission_model import Permission
from app.models.role_permission_model import RolePermission
from app.models.user_clinic_model import UserClinic
from app.models.user_clinic_role_model import UserClinicRole

from app.security.jwt_handler import create_access_token


def create_test_data(
    client,
    assign_permissions=True,
    assign_target_role=True,
):
    dependency = app.dependency_overrides[get_db]
    db_generator = dependency()
    db = next(db_generator)

    try:
        tenant = Tenant(
            name="Tenant API RBAC",
            status="active",
        )
        db.add(tenant)
        db.flush()

        clinic = Clinic(
            name="Clinic API RBAC",
            tenant_id=tenant.id,
        )
        db.add(clinic)
        db.flush()

        actor = User(
            email=f"actor{clinic.id}@api.test",
            is_active=True,
        )

        target = User(
            email=f"target{clinic.id}@api.test",
            is_active=True,
        )

        db.add_all([actor, target])
        db.flush()

        db.add_all([
            UserClinic(
                user_id=actor.id,
                clinic_id=clinic.id,
            ),
            UserClinic(
                user_id=target.id,
                clinic_id=clinic.id,
            ),
        ])

        actor_role = Role(
            name="API_ACTOR_ROLE",
            description="Role for API actor",
            is_active=True,
            is_system=False,
            clinic_id=clinic.id,
        )

        target_role = Role(
            name="API_TARGET_ROLE",
            description="Role for API target",
            is_active=True,
            is_system=False,
            clinic_id=clinic.id,
        )

        platform_role = Role(
            name="PLATFORM_SUPERADMIN",
            description="Platform administrator",
            is_active=True,
            is_system=True,
            clinic_id=None,
        )

        db.add_all([
            actor_role,
            target_role,
            platform_role,
        ])
        db.flush()

        db.add(
            UserClinicRole(
                user_id=actor.id,
                clinic_id=clinic.id,
                role_id=actor_role.id,
            )
        )

        # La asignación inicial del usuario objetivo es opcional.
        # Los tests de creación necesitan que todavía no exista.
        if assign_target_role:
            db.add(
                UserClinicRole(
                    user_id=target.id,
                    clinic_id=clinic.id,
                    role_id=target_role.id,
                )
            )

        if assign_permissions:
            for action in ("assign", "remove", "read"):
                permission = Permission(
                    name=f"user_clinic_role:{action}",
                    description=f"Permission to {action} roles",
                    resource="user_clinic_roles",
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
            "target_role_id": target_role.id,
            "platform_role_id": platform_role.id,
            "token": create_access_token(actor.id),
        }

    finally:
        db.close()
        db_generator.close()


def auth_headers(token):
    return {
        "Authorization": f"Bearer {token}",
    }


def test_user_clinic_role_create_requires_authentication(client):
    response = client.post(
        "/user_clinic_roles/clinics/1/users/1/roles/1",
    )

    assert response.status_code == 401


def test_user_clinic_role_create_requires_permission(client):
    data = create_test_data(
        client,
        assign_permissions=False,
    )

    response = client.post(
        (
            f"/user_clinic_roles/clinics/{data['clinic_id']}"
            f"/users/{data['target_id']}"
            f"/roles/{data['target_role_id']}"
        ),
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 403


def test_user_clinic_role_create_success(client):
    # El usuario objetivo debe comenzar sin el rol solicitado.
    data = create_test_data(
        client,
        assign_target_role=False,
    )

    response = client.post(
        (
            f"/user_clinic_roles/clinics/{data['clinic_id']}"
            f"/users/{data['target_id']}"
            f"/roles/{data['target_role_id']}"
        ),
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 201

    result = response.json()

    assert result["user_id"] == data["target_id"]
    assert result["clinic_id"] == data["clinic_id"]
    assert result["role_id"] == data["target_role_id"]


def test_user_clinic_role_create_rejects_platform_role(client):
    data = create_test_data(client)

    response = client.post(
        (
            f"/user_clinic_roles/clinics/{data['clinic_id']}"
            f"/users/{data['target_id']}"
            f"/roles/{data['platform_role_id']}"
        ),
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 403


def test_user_clinic_role_delete_success(client):
    # En este caso sí necesitamos que la asignación exista previamente.
    data = create_test_data(
        client,
        assign_target_role=True,
    )

    response = client.delete(
        (
            f"/user_clinic_roles/users/{data['target_id']}"
            f"/clinics/{data['clinic_id']}"
            f"/roles/{data['target_role_id']}"
        ),
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 204
    assert response.content == b""


def test_user_clinic_role_delete_requires_permission(client):
    data = create_test_data(
        client,
        assign_permissions=False,
    )

    response = client.delete(
        (
            f"/user_clinic_roles/users/{data['target_id']}"
            f"/clinics/{data['clinic_id']}"
            f"/roles/{data['target_role_id']}"
        ),
        headers=auth_headers(data["token"]),
    )

    assert response.status_code == 403
