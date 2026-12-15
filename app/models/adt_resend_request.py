from datetime import datetime, timezone
from app.extensions import db

class AdtResendRequest(db.Model):
    __tablename__ = "adt_resend_requests"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    source_system = db.Column(
        db.String(50),
        db.ForeignKey("adt_sources.source_system"),
        nullable=False
    )

    missing_seq = db.Column(
        db.Integer,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    requested_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    resolved_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    __table_args__ = (
        db.UniqueConstraint(
            "source_system",
            "missing_seq",
            name="uq_resend_source_sequence"
        ),
    )
