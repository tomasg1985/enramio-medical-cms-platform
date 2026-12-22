from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, ForeignKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user_model import User
    from app.models.clinic_model import Clinic
    from app.models.role_model import Role


class UserClinicRole(Base):
    __tablename__ = "user_clinic_roles"

    user_id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    clinic_id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="RESTRICT"),
        primary_key=True,
        nullable=False
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id", "clinic_id"],
            ["user_clinics.user_id", "user_clinics.clinic_id"],
            ondelete="CASCADE",
        ),
    )

    user: Mapped["User"] = relationship(
        back_populates="clinic_role_assignments"
    )

    clinic: Mapped["Clinic"] = relationship(
        back_populates="user_role_assignments"
    )

    role: Mapped["Role"] = relationship(
        back_populates="user_assignments"
    )