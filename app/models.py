from datetime import UTC, date, datetime

from app.extensions import db


def utc_now():
    return datetime.now(UTC).replace(tzinfo=None)


class EntryRegistry(db.Model):
    __tablename__ = "entry_registries"

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    registry_code = db.Column(db.String(16), nullable=False, unique=True, index=True)
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    sender = db.Column(db.String(255), nullable=False, index=True)
    reason = db.Column(db.Text, nullable=False)
    is_cancelled = db.Column(db.Boolean, nullable=False, default=False, index=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    cancellation_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    __table_args__ = (
        db.UniqueConstraint("number", "year", name="uq_entry_registry_number_year"),
        db.Index("ix_entry_registries_status_date", "is_cancelled", "date"),
    )

    def __repr__(self):
        return f"<EntryRegistry {self.registry_code}>"


class EntryRegistryCounter(db.Model):
    __tablename__ = "entry_registry_counters"

    year = db.Column(db.Integer, primary_key=True)
    current_number = db.Column(db.Integer, nullable=False, default=0)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )


class OutputRegistry(db.Model):
    __tablename__ = "output_registries"

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    registry_code = db.Column(db.String(16), nullable=False, unique=True, index=True)
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    sender = db.Column(db.String(255), nullable=False, index=True)
    recipient = db.Column(db.String(255), nullable=False, index=True)
    reason = db.Column(db.Text, nullable=False)
    is_cancelled = db.Column(db.Boolean, nullable=False, default=False, index=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    cancellation_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    __table_args__ = (
        db.UniqueConstraint("number", "year", name="uq_output_registry_number_year"),
        db.Index("ix_output_registries_status_date", "is_cancelled", "date"),
    )

    def __repr__(self):
        return f"<OutputRegistry {self.registry_code}>"


class OutputRegistryCounter(db.Model):
    __tablename__ = "output_registry_counters"

    year = db.Column(db.Integer, primary_key=True)
    current_number = db.Column(db.Integer, nullable=False, default=0)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )
