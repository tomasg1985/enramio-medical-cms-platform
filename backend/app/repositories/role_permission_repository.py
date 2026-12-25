
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.models.role_permission_model import RolePermission


class RolePermissionRepository:

    def create(
        self,
        db: Session,
        role_permission: RolePermission
    ) -> RolePermission:

        db.add(role_permission)
        db.flush()
        db.refresh(role_permission)

        return role_permission

    def get_by_role(
        self,
        db: Session,
        role_id: int
    ) -> list[RolePermission]:

        statement = select(RolePermission).where(
            RolePermission.role_id == role_id
        )

        result = db.execute(statement)

        return result.scalars().all()

    def get_by_role_and_permission(
        self,
        db: Session,
        role_id: int,
        permission_id: int
    ) -> RolePermission | None:

        statement = select(RolePermission).where(
            and_(
                RolePermission.role_id == role_id,
                RolePermission.permission_id == permission_id
            )
        )

        result = db.execute(statement)

        return result.scalar_one_or_none()

    def delete(
        self,
        db: Session,
        role_permission_data: RolePermission
    ) -> bool:

        db.delete(role_permission_data)
        db.flush()

        return True
