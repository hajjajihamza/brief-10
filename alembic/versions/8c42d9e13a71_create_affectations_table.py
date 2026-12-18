"""create affectations table

Revision ID: 8c42d9e13a71
Revises: bd28cdad7133
Create Date: 2026-12-18
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8c42d9e13a71"
down_revision: Union[str, Sequence[str], None] = "bd28cdad7133"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "affectations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("date_affectation", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id_gestionnaire", sa.Integer(), nullable=False),
        sa.Column("id_client", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["id_client"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["id_gestionnaire"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id_gestionnaire",
            "id_client",
            name="uq_affectation_gestionnaire_client",
        ),
    )
    op.create_index("ix_affectations_id", "affectations", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_affectations_id", table_name="affectations")
    op.drop_table("affectations")
