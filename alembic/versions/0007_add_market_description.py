"""Add optional description field to market.

Revision ID: 0007_add_market_description
Revises: 0006_add_market
Create Date: 2027-01-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0007_add_market_description"
down_revision: Union[str, None] = "0006_add_market"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("market", sa.Column("description", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("market", "description")
