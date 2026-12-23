from sqlalchemy import select, and_, or_
from sqlalchemy.orm import Session

from app.models.role_model import Role

class RoleRepository:
    def get_by_id(self, db: Session, role_id: int) -> Role | None:
        statement = (
            select(Role)
            .where(Role.id == role_id)
        )
        result = db.execute(statement)
        role = result.scalar_one_or_none()
    
        return role


    def get_roles(self, db: Session, clinic_id: int) -> list[Role]:
        statement = select(Role).where(
            or_(
                and_(
                    Role.is_system.is_(True),
                    Role.clinic_id.is_(None)
                ),
                and_(
                    Role.is_system.is_(False),
                    Role.clinic_id == clinic_id
                )
            )
        )
        result = db.execute(statement)
        roles = result.scalars().all()
    
        return roles


    def get_by_name(self, db: Session, clinic_id: int, name: str) -> Role | None:
        statement = select(Role).where(
                and_(
                    Role.name == name,
                    or_(
                        and_(
                            Role.is_system.is_(True),
                            Role.clinic_id.is_(None)
                        ),
                        and_(
                            Role.is_system.is_(False),
                            Role.clinic_id == clinic_id
                        )
                    )
                )
            )
        result = db.execute(statement)
        role = result.scalars().first()
        
        return role


    def create(self, db: Session, role: Role) -> Role:
        try:
            db.add(role)
            db.commit()
            db.refresh(role)

            return role
        except Exception:
            db.rollback()
            raise


    def update(self, db: Session, role: Role) -> Role:
        try:
            db.commit()
            db.refresh(role)

            return role
        except Exception:
            db.rollback()
            raise


    def deactivate(self, db: Session, role: Role) -> Role:
        try:
            
            role.is_active = False
            
            db.commit()
            db.refresh(role)
            
            return role
        
        except Exception:
            db.rollback()
            raise