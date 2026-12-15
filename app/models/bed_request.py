
from datetime import datetime, timezone

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class BedRequest(db.Model):

    __tablename__ = "bed_requests"

    VALID_URGENCY_LEVELS = {
        "low",
        "medium",
        "high",
        "critical"
    }

    VALID_ISOLATION_TYPES = {
        "none",
        "contact",
        "droplet",
        "airborne"
    }

    request_id = db.Column(
        db.String(50),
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
        db.String(20),
        nullable=False
    )

    requested_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now
    )

    assigned_bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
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

    def to_dict(self):

        return {
            "request_id": self.request_id,
            "patient_ref": self.patient_ref,
            "urgency": self.urgency,
            "needs_isolation": self.needs_isolation,
            "requested_ward": self.requested_ward,
            "gender": self.gender,
            "requested_at": (
                self.requested_at.isoformat()
                if self.requested_at else None
            ),
            "assigned_bed_id": self.assigned_bed_id,
            "status": self.status,
            "priority_score": self.priority_score
        }
