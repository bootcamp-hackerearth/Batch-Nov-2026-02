from datetime import datetime,timezone
from app.extensions import db

class Bed(db.Model):
    __tablename__ = "bed"

    STATUSES = (
        "available",
        "occupied",
        "reserved",
        "cleaning",
        "blocked"
    )

    bed_id = db.Column(
        db.String(20),
        primary_key=True
    )

    ward = db.Column(
        db.String(100),
        nullable=False
    )

    room = db.Column(
        db.String(50),
        nullable=False
    )

    gender_rule = db.Column(
        db.String(10),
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

    status_since = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    current_patient_ref = db.Column(
        db.String(50),
        nullable=True
    )


