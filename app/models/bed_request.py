
from datetime import datetime
from app.extensions import db

class BedRequest(db.Model):
    __tablename__ = "bed_requests"

    request_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    patient_ref = db.Column(
        db.String(64),
        db.ForeignKey("patients.patient_ref"),
        nullable=False
    )

    urgency = db.Column(db.Integer, nullable=False)
    required_ward = db.Column(db.String(50), nullable=False)
    isolation_type = db.Column(db.String(20), nullable=False, default="none")

    status = db.Column(db.String(20), nullable=False, default="waiting")

    requested_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    assigned_bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
        nullable=True
    )

    assigned_at = db.Column(db.DateTime, nullable=True)

    __table_args__ = (
        db.CheckConstraint(
            "urgency BETWEEN 1 AND 5",
            name="check_request_urgency"
        ),
        db.CheckConstraint(
            "isolation_type IN ('none', 'contact', 'droplet', 'airborne')",
            name="check_request_isolation"
        ),
        db.CheckConstraint(
            "status IN ('waiting', 'assigned', 'cancelled')",
            name="check_request_status"
        ),
    )