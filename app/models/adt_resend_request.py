
from datetime import datetime, timezone

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class AdtResendRequest(db.Model):

    __tablename__ = "adt_resend_requests"

    request_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    source_system = db.Column(
        db.String(100),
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
        db.DateTime,
        nullable=False,
        default=utc_now
    )

    received_at = db.Column(
        db.DateTime,
        nullable=True
    )

    __table_args__ = (
        db.UniqueConstraint(
            "source_system",
            "missing_seq",
            name="unique_resend_request"
        ),
    )

    def to_dict(self):
        return {
            "request_id": self.request_id,
            "source_system": self.source_system,
            "missing_seq": self.missing_seq,
            "status": self.status,
            "requested_at": self.requested_at.isoformat(),
            "received_at": (
                self.received_at.isoformat()
                if self.received_at else None
            )
        }
