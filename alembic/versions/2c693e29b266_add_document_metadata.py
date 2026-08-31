"""add document metadata

Revision ID: 2c693e29b266
Revises: 2943b9e26ea9
Create Date: 2026-08-06 14:52:25.037598

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2c693e29b266'
down_revision: Union[str, Sequence[str], None] = '2943b9e26ea9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade():
    op.add_column(
        "documents",
        sa.Column("title", sa.String(), nullable=True),
    )

    op.add_column(
        "documents",
        sa.Column("author", sa.String(), nullable=True),
    )

    op.add_column(
        "documents",
        sa.Column("tags", sa.String(), nullable=True),
    )

    op.add_column(
        "documents",
        sa.Column("category", sa.String(), nullable=True),
    )

def downgrade():
    op.drop_column("documents", "category")
    op.drop_column("documents", "tags")
    op.drop_column("documents", "author")
    op.drop_column("documents", "title")