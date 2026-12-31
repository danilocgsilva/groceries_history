"""Use singular grocery table and remove prices.

Revision ID: 0002_simplify_grocery
Revises: 0001_create_groceries
Create Date: 2026-12-31
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_simplify_grocery"
down_revision: Union[str, None] = "0001_create_groceries"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index("ix_groceries_id", table_name="groceries")
    op.rename_table("groceries", "grocery")
    op.execute("ALTER SEQUENCE groceries_id_seq RENAME TO grocery_id_seq")
    op.drop_column("grocery", "price")
    op.create_index("ix_grocery_id", "grocery", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_grocery_id", table_name="grocery")
    # The removed price values cannot be recovered; restore the column as zero.
    op.add_column(
        "grocery",
        sa.Column("price", sa.Float(), server_default=sa.text("0"), nullable=False),
    )
    op.alter_column("grocery", "price", server_default=None)
    op.rename_table("grocery", "groceries")
    op.execute("ALTER SEQUENCE grocery_id_seq RENAME TO groceries_id_seq")
    op.create_index("ix_groceries_id", "groceries", ["id"], unique=False)
