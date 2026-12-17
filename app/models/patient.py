from datetime import datetime
from app.extensions import db

class Patient(db.Model):
    __tablename__ = "patients"

    patient_ref = db.Column(db.String(64), primary_key=True)
    gender = db.Column(db.String(10), nullable=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.CheckConstraint(
            "gender IN ('male', 'female')",
            name="check_patient_gender"
        ),
    )