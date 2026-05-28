"""create output registry tables

Revision ID: a8d4e2f1c390
Revises: f3a1b7c9d024
Create Date: 2026-05-28 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "a8d4e2f1c390"
down_revision = "f3a1b7c9d024"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "output_registries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("registry_code", sa.String(length=16), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("sender", sa.String(length=255), nullable=False),
        sa.Column("recipient", sa.String(length=255), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("is_cancelled", sa.Boolean(), nullable=False),
        sa.Column("cancelled_at", sa.DateTime(), nullable=True),
        sa.Column("cancellation_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("number", "year", name="uq_output_registry_number_year"),
    )
    with op.batch_alter_table("output_registries", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_output_registries_date"), ["date"], unique=False)
        batch_op.create_index(batch_op.f("ix_output_registries_is_cancelled"), ["is_cancelled"], unique=False)
        batch_op.create_index(batch_op.f("ix_output_registries_recipient"), ["recipient"], unique=False)
        batch_op.create_index(batch_op.f("ix_output_registries_registry_code"), ["registry_code"], unique=True)
        batch_op.create_index(batch_op.f("ix_output_registries_sender"), ["sender"], unique=False)
        batch_op.create_index("ix_output_registries_status_date", ["is_cancelled", "date"], unique=False)

    op.create_table(
        "output_registry_counters",
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("current_number", sa.Integer(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("year"),
    )


def downgrade():
    op.drop_table("output_registry_counters")
    with op.batch_alter_table("output_registries", schema=None) as batch_op:
        batch_op.drop_index("ix_output_registries_status_date")
        batch_op.drop_index(batch_op.f("ix_output_registries_sender"))
        batch_op.drop_index(batch_op.f("ix_output_registries_registry_code"))
        batch_op.drop_index(batch_op.f("ix_output_registries_recipient"))
        batch_op.drop_index(batch_op.f("ix_output_registries_is_cancelled"))
        batch_op.drop_index(batch_op.f("ix_output_registries_date"))

    op.drop_table("output_registries")
