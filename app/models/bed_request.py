from datetime import datetime, timezone
from app.extensions import db

class BedRequest(db.Model):
    __tablename__ = "bed_requests"

    URGENCY_LEVELS = (
        "low",
        "medium",
        "high",
        "critical"
    )

    STATUSES = (
        "pending",
        "assigned",
        "cancelled"
    )

    request_id = db.Column(
        db.String(20),
        primary_key=True
    )

    patient_ref = db.Column(
        db.String(50),
        nullable=False
    )

    urgency = db.Column(
        db.String(20),
        nullable=False
    )

    needs_isolation = db.Column(
        db.String(20),
        nullable=False,
        default="none"
    )

    requested_ward = db.Column(
        db.String(100),
        nullable=False
    )

    gender = db.Column(
        db.String(10),
        nullable=False
    )

    requested_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    assigned_bed_id = db.Column(
        db.String(20),
        db.ForeignKey("bed.bed_id"),
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    priority_score = db.Column(
        db.Integer,
        nullable=True
    )
