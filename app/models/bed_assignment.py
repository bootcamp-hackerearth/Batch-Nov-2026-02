
from datetime import datetime, timezone

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Assignment(db.Model):

    __tablename__ = "assignments"

    assignment_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    request_id = db.Column(
        db.String(50),
        db.ForeignKey("bed_requests.request_id"),
        nullable=False
    )

    patient_ref = db.Column(
        db.String(50),
        nullable=False
    )

    bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
        nullable=False
    )

    assigned_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="reserved"
    )

    def to_dict(self):

        return {
            "assignment_id": self.assignment_id,
            "request_id": self.request_id,
            "patient_ref": self.patient_ref,
            "bed_id": self.bed_id,
            "assigned_at": (
                self.assigned_at.isoformat()
                if self.assigned_at else None
            ),
            "status": self.status
        }
