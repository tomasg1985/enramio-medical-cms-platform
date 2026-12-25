
from sqlalchemy import and_, select, func
from sqlalchemy.orm import Session

from app.models.permission_model import Permission


class PermissionRepository:

    def get_by_id(
        self,
        db: Session,
        permission_id: int,
    ) -> Permission | None:

        statement = select(Permission).where(
            Permission.id == permission_id
        )

        result = db.execute(statement)

        return result.scalar_one_or_none()

    def get_by_resource_action(
        self,
        db: Session,
        resource: str,
        action: str,
    ) -> Permission | None:

        normalized_resource = resource.lower().strip()
        normalized_action = action.lower().strip()

        statement = select(Permission).where(
            and_(
                func.lower(func.trim(Permission.resource)) == normalized_resource,
                func.lower(func.trim(Permission.action)) == normalized_action,
            )
        )

        result = db.execute(statement)

        return result.scalar_one_or_none()

    def get_permissions(
        self,
        db: Session,
    ) -> list[Permission]:

        statement = select(Permission).order_by(
            Permission.id
        )

        result = db.execute(statement)

        return result.scalars().all()

    def create(
        self,
        db: Session,
        permission: Permission,
    ) -> Permission:

        db.add(permission)
        db.flush()
        db.refresh(permission)

        return permission

    def update(
        self,
        db: Session,
        permission: Permission,
    ) -> Permission:

        db.flush()

        return permission
