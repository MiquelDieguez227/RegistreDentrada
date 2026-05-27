"""make entry updated at optional

Revision ID: c7e2a4b9d013
Revises: 9c4b6f2d8a10
Create Date: 2026-05-27 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "c7e2a4b9d013"
down_revision = "9c4b6f2d8a10"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.alter_column(
            "updated_at",
            existing_type=sa.DateTime(),
            nullable=True,
        )
    op.execute("UPDATE entry_registries SET updated_at = NULL")


def downgrade():
    op.execute("UPDATE entry_registries SET updated_at = created_at WHERE updated_at IS NULL")
    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.alter_column(
            "updated_at",
            existing_type=sa.DateTime(),
            nullable=False,
        )
