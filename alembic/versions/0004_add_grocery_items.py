"""Add grocery items related to groceries.

Revision ID: 0004_add_grocery_items
Revises: 0003_name_only_grocery
Create Date: 2026-12-31
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004_add_grocery_items"
down_revision: Union[str, None] = "0003_name_only_grocery"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "grocery_item",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("grocery_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.ForeignKeyConstraint(["grocery_id"], ["grocery.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_grocery_item_grocery_id",
        "grocery_item",
        ["grocery_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_grocery_item_grocery_id", table_name="grocery_item")
    op.drop_table("grocery_item")
