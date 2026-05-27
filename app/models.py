from datetime import date, datetime

from app.extensions import db


class EntryRegistry(db.Model):
    __tablename__ = "entry_registries"

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    registry_code = db.Column(db.String(16), nullable=False, unique=True, index=True)
    date = db.Column(db.Date, nullable=False, default=date.today)
    sender = db.Column(db.String(255), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    __table_args__ = (
        db.UniqueConstraint("number", "year", name="uq_entry_registry_number_year"),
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
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
