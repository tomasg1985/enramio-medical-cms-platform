
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.models.role_model import Role


class RoleRepository:

    def get_by_id(
        self,
        db: Session,
        role_id: int,
    ) -> Role | None:

        statement = select(Role).where(
            Role.id == role_id
        )

        return db.execute(statement).scalar_one_or_none()

    def get_roles(
        self,
        db: Session,
        clinic_id: int,
    ) -> list[Role]:

        statement = (
            select(Role)
            .where(
                or_(
                    and_(
                        Role.is_system.is_(True),
                        Role.clinic_id.is_(None),
                    ),
                    and_(
                        Role.is_system.is_(False),
                        Role.clinic_id == clinic_id,
                    ),
                )
            )
            .order_by(
                Role.name,
                Role.id,
            )
        )

        return list(
            db.execute(statement).scalars().all()
        )

    def get_by_name(
        self,
        db: Session,
        clinic_id: int,
        name: str,
    ) -> Role | None:

        normalized_name = name.strip().lower()

        statement = select(Role).where(
            and_(
                func.lower(func.trim(Role.name))
                == normalized_name,
                or_(
                    and_(
                        Role.is_system.is_(True),
                        Role.clinic_id.is_(None),
                    ),
                    and_(
                        Role.is_system.is_(False),
                        Role.clinic_id == clinic_id,
                    ),
                ),
            )
        )

        return db.execute(statement).scalar_one_or_none()

    def create(
        self,
        db: Session,
        role: Role,
    ) -> Role:

        db.add(role)
        db.flush()
        db.refresh(role)

        return role

    def update(
        self,
        db: Session,
        role: Role,
    ) -> Role:

        db.flush()
        db.refresh(role)

        return role
