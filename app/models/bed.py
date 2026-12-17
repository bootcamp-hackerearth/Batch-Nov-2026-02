from datetime import datetime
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
    ward = db.Column(db.String(50), nullable=False)
    room = db.Column(db.String(20), nullable=False)
    bay = db.Column(db.String(20), nullable=False)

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
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    current_patient_ref = db.Column(
        db.String(64),
        nullable=True
    )

    __table_args__ = (
        db.CheckConstraint(
            "gender_rule IN ('any', 'male', 'female')",
            name="check_bed_gender"
        ),
        db.CheckConstraint(
            "isolation_type IN ('none', 'contact', 'droplet', 'airborne')",
            name="check_bed_isolation"
        ),
        db.CheckConstraint(
            "status IN ('available', 'occupied', 'reserved', 'cleaning', 'blocked')",
            name="check_bed_status"
        ),
    )
