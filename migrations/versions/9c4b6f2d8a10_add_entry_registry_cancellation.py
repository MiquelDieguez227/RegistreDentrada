"""add entry registry cancellation

Revision ID: 9c4b6f2d8a10
Revises: 3877e4d5a615
Create Date: 2026-05-27 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "9c4b6f2d8a10"
down_revision = "3877e4d5a615"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_cancelled",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            )
        )
        batch_op.add_column(sa.Column("cancelled_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("cancellation_reason", sa.Text(), nullable=True))

    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.alter_column("is_cancelled", server_default=None)


def downgrade():
    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.drop_column("cancellation_reason")
        batch_op.drop_column("cancelled_at")
        batch_op.drop_column("is_cancelled")
