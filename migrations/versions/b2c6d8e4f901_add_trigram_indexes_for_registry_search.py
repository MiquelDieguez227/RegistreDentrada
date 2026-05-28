"""add trigram indexes for registry search

Revision ID: b2c6d8e4f901
Revises: a8d4e2f1c390
Create Date: 2026-05-28 10:50:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = "b2c6d8e4f901"
down_revision = "a8d4e2f1c390"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    with op.get_context().autocommit_block():
        op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    with op.get_context().autocommit_block():
        op.create_index(
            "ix_entry_registries_sender_trgm",
            "entry_registries",
            ["sender"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"sender": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_entry_registries_reason_trgm",
            "entry_registries",
            ["reason"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"reason": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_entry_registries_registry_code_trgm",
            "entry_registries",
            ["registry_code"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"registry_code": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_entry_registries_year_number_desc",
            "entry_registries",
            ["year", "number"],
            unique=False,
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_output_registries_sender_trgm",
            "output_registries",
            ["sender"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"sender": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_output_registries_recipient_trgm",
            "output_registries",
            ["recipient"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"recipient": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_output_registries_reason_trgm",
            "output_registries",
            ["reason"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"reason": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_output_registries_registry_code_trgm",
            "output_registries",
            ["registry_code"],
            unique=False,
            postgresql_using="gin",
            postgresql_ops={"registry_code": "gin_trgm_ops"},
            postgresql_concurrently=True,
        )
        op.create_index(
            "ix_output_registries_year_number_desc",
            "output_registries",
            ["year", "number"],
            unique=False,
            postgresql_concurrently=True,
        )


def downgrade():
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    with op.get_context().autocommit_block():
        op.drop_index(
            "ix_output_registries_year_number_desc",
            table_name="output_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_output_registries_registry_code_trgm",
            table_name="output_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_output_registries_reason_trgm",
            table_name="output_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_output_registries_recipient_trgm",
            table_name="output_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_output_registries_sender_trgm",
            table_name="output_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_entry_registries_year_number_desc",
            table_name="entry_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_entry_registries_registry_code_trgm",
            table_name="entry_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_entry_registries_reason_trgm",
            table_name="entry_registries",
            postgresql_concurrently=True,
        )
        op.drop_index(
            "ix_entry_registries_sender_trgm",
            table_name="entry_registries",
            postgresql_concurrently=True,
        )
