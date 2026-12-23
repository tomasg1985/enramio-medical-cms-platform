from sqlalchemy import select, and_
from sqlalchemy.orm import Session

from app.models.user_clinic_role_model import UserClinicRole

class UserClinicRoleRepository:
    
    def get_by_clinic(self, db: Session, clinic_id: int) -> list[UserClinicRole]:
        statement = (
            select(UserClinicRole)
            .where(
                UserClinicRole.clinic_id == clinic_id)
        )
        result = db.execute(statement)
        assignments = result.scalars().all()
        
        return assignments


    def get_by_user_and_clinic(self, db: Session, user_id: int, clinic_id: int) -> list[UserClinicRole]: 
        statement = (
            select(UserClinicRole)
            .where(
                and_(
                    UserClinicRole.user_id == user_id,
                    UserClinicRole.clinic_id == clinic_id
                )
            )
        )
        result = db.execute(statement)
        assignments = result.scalars().all()
        
        return assignments


    def get_by_user_clinic_role(self, db: Session, user_id: int, clinic_id: int, role_id: int) -> UserClinicRole | None:
        statement = (
            select(UserClinicRole)
            .where(
                and_(    
                    UserClinicRole.user_id == user_id,
                    UserClinicRole.clinic_id == clinic_id,
                    UserClinicRole.role_id == role_id
                )
            )
        )
        result = db.execute(statement)
        user_clinic_role = result.scalar_one_or_none()
        
        return user_clinic_role


    def create(self, db: Session, user_clinic_role: UserClinicRole) -> UserClinicRole:
        try:
            db.add(user_clinic_role)
            db.commit()
            db.refresh(user_clinic_role)

            return user_clinic_role

        except Exception:
            db.rollback()
            raise
        
        
    def delete(self, db: Session, user_clinic_role: UserClinicRole) -> bool:
        try:
            db.delete(user_clinic_role)
            db.commit()
            
            return True
        
        except Exception:
            db.rollback()
            raise