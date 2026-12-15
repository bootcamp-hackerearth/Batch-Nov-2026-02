from datetime import datetime, timezone

from app.extensions import db

class AdtEvent(db.Model):
    __tablename__ = "adt_events"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    source_system = db.Column(
        db.String(50),
        nullable=False
    )

    source_seq = db.Column(
        db.Integer,
        nullable=False
    )

    event_type = db.Column(
        db.String(20),
        nullable=False
    )

    patient_ref = db.Column(
        db.String(50),
        nullable=False
    )

    from_bed_id = db.Column(
        db.String(20),
        nullable=True
    )

    to_bed_id = db.Column(
        db.String(20),
        nullable=True
    )

    processing_status = db.Column(
        db.String(20),
        nullable=False,
        default="received"
    )

    anomaly = db.Column(
        db.String(255),
        nullable=True
    )

    received_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    processed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    __table_args__ = (
        db.UniqueConstraint(
            "source_system",
            "source_seq",
            name="uq_adt_source_sequence"
        ),
    )
