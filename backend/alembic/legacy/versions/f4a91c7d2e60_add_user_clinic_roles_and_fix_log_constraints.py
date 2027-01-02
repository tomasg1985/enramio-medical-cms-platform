
"""add user clinic roles and fix log constraints

Revision ID: f4a91c7d2e60
Revises: d10809e56151
Create Date: 2026-12-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers.
revision: str = "f4a91c7d2e60"
down_revision: Union[str, Sequence[str], None] = "d10809e56151"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create clinic-scoped role assignments and correct log constraints."""

    # ============================================================
    # 1. USER_CLINIC_ROLES
    # ============================================================
    #
    # No se migran registros desde user_roles.
    # Las asignaciones globales y las asignaciones por clínica
    # representan ámbitos de autorización diferentes.
    #
    # Se reproducen las cuatro relaciones del modelo:
    # - user_id -> users.id
    # - clinic_id -> clinics.id
    # - role_id -> roles.id (RESTRICT)
    # - (user_id, clinic_id) -> user_clinics
    #   (CASCADE)
    #
    op.create_table(
        "user_clinic_roles",

        sa.Column(
            "user_id",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "clinic_id",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "role_id",
            sa.Integer(),
            nullable=False,
        ),

        sa.PrimaryKeyConstraint(
            "user_id",
            "clinic_id",
            "role_id",
        ),

        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),

        sa.ForeignKeyConstraint(
            ["clinic_id"],
            ["clinics.id"],
        ),

        sa.ForeignKeyConstraint(
            ["role_id"],
            ["roles.id"],
            ondelete="RESTRICT",
        ),

        sa.ForeignKeyConstraint(
            ["user_id", "clinic_id"],
            ["user_clinics.user_id", "user_clinics.clinic_id"],
            ondelete="CASCADE",
        ),
    )

    # ============================================================
    # 2. AUDIT_LOGS: NORMALIZACIÓN TEMPORAL
    # ============================================================
    #
    # Los valores históricos sin zona horaria se interpretan
    # como UTC. No se convierten suponiendo la zona local.
    #
    op.alter_column(
        "audit_logs",
        "occurred_at",
        existing_type=sa.DateTime(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=False,
        postgresql_using="occurred_at AT TIME ZONE 'UTC'",
    )

    # ============================================================
    # 3. SYSTEM_LOGS: NORMALIZACIÓN TEMPORAL
    # ============================================================

    op.alter_column(
        "system_logs",
        "occurred_at",
        existing_type=sa.DateTime(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=False,
        postgresql_using="occurred_at AT TIME ZONE 'UTC'",
    )

    # ============================================================
    # 4. AUDIT_LOGS: CLAVES FORÁNEAS
    # ============================================================

    op.drop_constraint(
        "audit_logs_actor_user_id_fkey",
        "audit_logs",
        type_="foreignkey",
    )

    op.drop_constraint(
        "audit_logs_clinic_id_fkey",
        "audit_logs",
        type_="foreignkey",
    )

    op.create_foreign_key(
        None,
        "audit_logs",
        "users",
        ["actor_user_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_foreign_key(
        None,
        "audit_logs",
        "clinics",
        ["clinic_id"],
        ["id"],
        ondelete="SET NULL",
    )

    # ============================================================
    # 5. SYSTEM_LOGS: CLAVES FORÁNEAS
    # ============================================================

    op.drop_constraint(
        "system_logs_actor_user_id_fkey",
        "system_logs",
        type_="foreignkey",
    )

    op.drop_constraint(
        "system_logs_clinic_id_fkey",
        "system_logs",
        type_="foreignkey",
    )

    op.create_foreign_key(
        None,
        "system_logs",
        "users",
        ["actor_user_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_foreign_key(
        None,
        "system_logs",
        "clinics",
        ["clinic_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    """Reverse this revision.

    Downgrade must only be tested on disposable databases.
    """

    # ============================================================
    # 1. RESTAURAR FK DE SYSTEM_LOGS
    # ============================================================

    op.drop_constraint(
        "system_logs_actor_user_id_fkey",
        "system_logs",
        type_="foreignkey",
    )

    op.drop_constraint(
        "system_logs_clinic_id_fkey",
        "system_logs",
        type_="foreignkey",
    )

    op.create_foreign_key(
        None,
        "system_logs",
        "users",
        ["actor_user_id"],
        ["id"],
    )

    op.create_foreign_key(
        None,
        "system_logs",
        "clinics",
        ["clinic_id"],
        ["id"],
    )

    # ============================================================
    # 2. RESTAURAR FK DE AUDIT_LOGS
    # ============================================================

    op.drop_constraint(
        "audit_logs_actor_user_id_fkey",
        "audit_logs",
        type_="foreignkey",
    )

    op.drop_constraint(
        "audit_logs_clinic_id_fkey",
        "audit_logs",
        type_="foreignkey",
    )

    op.create_foreign_key(
        None,
        "audit_logs",
        "users",
        ["actor_user_id"],
        ["id"],
    )

    op.create_foreign_key(
        None,
        "audit_logs",
        "clinics",
        ["clinic_id"],
        ["id"],
    )

    # ============================================================
    # 3. RESTAURAR TIMESTAMPS SIN ZONA HORARIA
    # ============================================================
    #
    # Se conserva la representación UTC como fecha/hora naive.
    #

    op.alter_column(
        "system_logs",
        "occurred_at",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        existing_nullable=False,
        postgresql_using="occurred_at AT TIME ZONE 'UTC'",
    )

    op.alter_column(
        "audit_logs",
        "occurred_at",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        existing_nullable=False,
        postgresql_using="occurred_at AT TIME ZONE 'UTC'",
    )

    # ============================================================
    # 4. ELIMINAR USER_CLINIC_ROLES
    # ============================================================

    op.drop_table("user_clinic_roles")
