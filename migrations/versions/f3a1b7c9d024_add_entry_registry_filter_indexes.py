"""add entry registry filter indexes

Revision ID: f3a1b7c9d024
Revises: c7e2a4b9d013
Create Date: 2026-05-27 00:00:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = "f3a1b7c9d024"
down_revision = "c7e2a4b9d013"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_entry_registries_date"), ["date"], unique=False)
        batch_op.create_index(batch_op.f("ix_entry_registries_is_cancelled"), ["is_cancelled"], unique=False)
        batch_op.create_index(batch_op.f("ix_entry_registries_sender"), ["sender"], unique=False)
        batch_op.create_index("ix_entry_registries_status_date", ["is_cancelled", "date"], unique=False)


def downgrade():
    with op.batch_alter_table("entry_registries", schema=None) as batch_op:
        batch_op.drop_index("ix_entry_registries_status_date")
        batch_op.drop_index(batch_op.f("ix_entry_registries_sender"))
        batch_op.drop_index(batch_op.f("ix_entry_registries_is_cancelled"))
        batch_op.drop_index(batch_op.f("ix_entry_registries_date"))
