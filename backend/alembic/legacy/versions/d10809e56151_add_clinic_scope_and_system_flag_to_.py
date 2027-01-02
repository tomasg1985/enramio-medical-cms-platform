"""add clinic scope and system flag to roles

Revision ID: d10809e56151
Revises: c23e62bd046b
Create Date: 2026-12-27 16:47:05.653181

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd10809e56151'
down_revision: Union[str, Sequence[str], None] = 'c23e62bd046b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    """Add clinic scope and system flag to roles."""

    # 1. Agregar el ámbito clínico.
    op.add_column(
        "roles",
        sa.Column(
            "clinic_id",
            sa.Integer(),
            nullable=True,
        ),
    )

    # 2. Agregar is_system.
    # El valor predeterminado permite completar registros existentes.
    op.add_column(
        "roles",
        sa.Column(
            "is_system",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )

    # 3. Crear la clave foránea hacia clinics.
    op.create_foreign_key(
        "fk_roles_clinic_id_clinics",
        "roles",
        "clinics",
        ["clinic_id"],
        ["id"],
    )

    # 4. Retirar el default del servidor.
    # El modelo SQLAlchemy conserva default=False.
    op.alter_column(
        "roles",
        "is_system",
        existing_type=sa.Boolean(),
        server_default=None,
        existing_nullable=False,
    )


def downgrade() -> None:
    """Remove clinic scope and system flag from roles."""

    # 1. Eliminar primero la clave foránea.
    op.drop_constraint(
        "fk_roles_clinic_id_clinics",
        "roles",
        type_="foreignkey",
    )

    # 2. Eliminar las columnas incorporadas.
    op.drop_column("roles", "is_system")
    op.drop_column("roles", "clinic_id")
