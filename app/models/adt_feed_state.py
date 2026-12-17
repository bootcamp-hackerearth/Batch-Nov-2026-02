from datetime import datetime, timezone
from app.extensions import db

class AdtSource(db.Model):
    __tablename__ = "adt_sources"

    source_system = db.Column(
        db.String(10),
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
        default="healthy"
    )

    last_received_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )
