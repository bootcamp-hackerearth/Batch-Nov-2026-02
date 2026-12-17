
from datetime import datetime
from app.extensions import db


class ADTEvent(db.Model):
    __tablename__ = "adt_events"

    event_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    source_system = db.Column(db.String(50), nullable=False)
    source_seq = db.Column(db.Integer, nullable=False)

    event_type = db.Column(db.String(20), nullable=False)
    patient_ref = db.Column(db.String(64), nullable=False)

    bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
        nullable=True
    )

    destination_bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
        nullable=True
    )

    received_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    status = db.Column(db.String(20), nullable=False, default="pending")

    __table_args__ = (
        db.UniqueConstraint(
            "source_system",
            "source_seq",
            name="unique_source_sequence"
        ),
        db.CheckConstraint(
            "event_type IN ('admit', 'discharge', 'transfer')",
            name="check_adt_event_type"
        ),
        db.CheckConstraint(
            "status IN ('pending', 'processed', 'rejected')",
            name="check_adt_event_status"
        )
    )
