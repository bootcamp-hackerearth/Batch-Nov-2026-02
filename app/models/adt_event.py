
from datetime import datetime, timezone

from app.extensions import db


class AdtEvent(db.Model):

    __tablename__ = "adt_events"

    event_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    source_system = db.Column(db.String(100), nullable=False)
    source_seq = db.Column(db.Integer, nullable=False)

    event_type = db.Column(db.String(20), nullable=False)
    patient_ref = db.Column(db.String(50), nullable=False)

    from_bed_id = db.Column(db.String(20), nullable=True)
    to_bed_id = db.Column(db.String(20), nullable=True)

    event_time = db.Column(db.String(40), nullable=False)
    received_at = db.Column(
        db.String(40),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).isoformat()
    )

    applied = db.Column(db.Boolean, default=False, nullable=False)
    anomaly = db.Column(db.String(255), nullable=True)
    processing_status = db.Column(
    db.String(20),
    nullable=False,
    default="received"
)
    __table_args__ = (
        db.UniqueConstraint(
            "source_system",
            "source_seq",
            name="unique_source_sequence"
        ),
    )

    def to_dict(self):
        return {
            "event_id": self.event_id,
            "source_system": self.source_system,
            "source_seq": self.source_seq,
            "event_type": self.event_type,
            "patient_ref": self.patient_ref,
            "from_bed_id": self.from_bed_id,
            "to_bed_id": self.to_bed_id,
            "event_time": self.event_time,
            "received_at": self.received_at,
            "applied": self.applied,
            "anomaly": self.anomaly
        }
