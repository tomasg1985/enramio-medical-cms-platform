
from typing import TYPE_CHECKING

from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.professional_model import Professional
    from app.models.patient_model import Patient
    from app.models.clinic_model import Clinic
    from app.models.user_model import User
    from app.models.permission_model import Permission
    from app.models.user_clinic_role_model import UserClinicRole


class Role(Base):
    __tablename__ = "roles"

    __table_args__ = (
        CheckConstraint(
            """
            (is_system IS TRUE AND clinic_id IS NULL)
            OR
            (is_system IS FALSE AND clinic_id IS NOT NULL)
            """,
            name="ck_roles_system_clinic_consistency",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        default=datetime.now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
    )

    users: Mapped[list["User"]] = relationship(
        secondary="user_roles",
        back_populates="roles",
    )

    permissions: Mapped[list["Permission"]] = relationship(
        secondary="role_permissions",
        back_populates="roles",
    )

    clinic_id: Mapped[int | None] = mapped_column(
        ForeignKey("clinics.id"),
        nullable=True,
    )

    is_system: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )

    clinic: Mapped["Clinic | None"] = relationship(
        back_populates="custom_roles",
    )

    user_assignments: Mapped[list["UserClinicRole"]] = relationship(
        back_populates="role",
    )
