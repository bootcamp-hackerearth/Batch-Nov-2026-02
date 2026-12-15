
from datetime import datetime, timezone

from app.extensions import db


class Bed(db.Model):

    __tablename__ = "beds"

    STATUSES = (
        "available",
        "occupied",
        "reserved",
        "cleaning",
        "blocked"
    )

    bed_id = db.Column(db.String(20), primary_key=True)

    ward = db.Column(db.String(100), nullable=False)

    room = db.Column(db.String(50), nullable=False)

    gender_rule = db.Column(
        db.String(20),
        nullable=False,
        default="any"
    )

    isolation_type = db.Column(
        db.String(20),
        nullable=False,
        default="none"
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="available"
    )

    # Keep ISO string format for compatibility with Sprint 1
    status_since = db.Column(
        db.String(40),
        nullable=False
    )

    current_patient_ref = db.Column(
        db.String(50),
        nullable=True
    )

    def __init__(
        self,
        bed_id,
        ward,
        room,
        gender_rule="any",
        isolation_type="none",
        status="available",
        status_since=None,
        current_patient_ref=None
    ):

        self.bed_id = bed_id
        self.ward = ward
        self.room = room
        self.gender_rule = gender_rule
        self.isolation_type = isolation_type
        self.status = status

        self.status_since = (
            status_since
            or datetime.now(timezone.utc).isoformat()
        )

        self.current_patient_ref = current_patient_ref

    def set_status(self, status, patient_ref=None):

        if status not in self.STATUSES:
            raise ValueError(f"Unknown bed status: {status}")

        self.status = status

        if status in ("occupied", "reserved"):
            self.current_patient_ref = patient_ref
        else:
            self.current_patient_ref = None

        self.status_since = datetime.now(timezone.utc).isoformat()

    def to_dict(self):

        return {
            "bed_id": self.bed_id,
            "ward": self.ward,
            "room": self.room,
            "gender_rule": self.gender_rule,
            "isolation_type": self.isolation_type,
            "status": self.status,
            "status_since": self.status_since,
            "current_patient_ref": self.current_patient_ref
        }

    @classmethod
    def from_dict(cls, data):

        return cls(
            bed_id=data["bed_id"],
            ward=data["ward"],
            room=data["room"],
            gender_rule=data.get("gender_rule", "any"),
            isolation_type=data.get("isolation_type", "none"),
            status=data.get("status", "available"),
            status_since=data.get("status_since"),
            current_patient_ref=data.get("current_patient_ref")
        )
