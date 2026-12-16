from datetime import datetime, timezone

from app.extensions import db

class BedAssignment(db.Model):
    __tablename__ = "bed_assignments"

    assignment_id = db.Column(
        db.String(20),
        primary_key=True
    )

    request_id = db.Column(
        db.String(20),
        db.ForeignKey("bed_requests.request_id"),
        nullable=False,
        unique=True
    )

    bed_id = db.Column(
        db.String(20),
        db.ForeignKey("bed.bed_id"),
        nullable=False
    )

    assigned_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
