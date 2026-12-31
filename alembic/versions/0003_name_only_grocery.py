"""Keep only the grocery name.

Revision ID: 0003_name_only_grocery
Revises: 0002_simplify_grocery
Create Date: 2026-12-31
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_name_only_grocery"
down_revision: Union[str, None] = "0002_simplify_grocery"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("grocery", "category")
    op.drop_column("grocery", "quantity")


def downgrade() -> None:
    # The removed values cannot be recovered; restore required fields with placeholders.
    op.add_column(
        "grocery",
        sa.Column(
            "category",
            sa.String(length=50),
            server_default=sa.text("'Uncategorized'"),
            nullable=False,
        ),
    )
    op.add_column(
        "grocery",
        sa.Column("quantity", sa.Integer(), server_default=sa.text("1"), nullable=False),
    )
    op.alter_column("grocery", "category", server_default=None)
    op.alter_column("grocery", "quantity", server_default=None)
