
from datetime import datetime, timezone

from app.extensions import db


class AdtSource(db.Model):

    __tablename__ = "adt_sources"

    source_system = db.Column(
        db.String(100),
        primary_key=True
    )

    last_applied_seq = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    feed_state = db.Column(
        db.String(20),
        nullable=False,
        default="ok"
    )

    last_received_at = db.Column(
        db.DateTime,
        nullable=True
    )

    def to_dict(self):
        return {
            "source_system": self.source_system,
            "last_applied_seq": self.last_applied_seq,
            "feed_state": self.feed_state,
            "last_received_at": (
                self.last_received_at.isoformat()
                if self.last_received_at else None
            )
        }
