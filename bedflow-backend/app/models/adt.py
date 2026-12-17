from sqlalchemy.orm import Mapped,mapped_column

from app.database.extensions import db
from app.models.base import Timestamp
from app.utils import clock

class FeedSource(db.Model):

    __tablename__="feed_sources"

    source_system:Mapped[str]=mapped_column(db.String(30),primary_key=True)
    last_applied_seq:Mapped[int]
    feed_state: Mapped[str] = mapped_column(db.String(20), default="ok")
    last_received_at = mapped_column(Timestamp, nullable=True)

class ADTEvent(db.Model):
    __tablename__="adt_events"

    __table_args__ = (
        db.UniqueConstraint("source_system", "source_seq", name="uq_adt_source_seq"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source_system: Mapped[str] = mapped_column(db.ForeignKey("feed_sources.source_system"))
    source_seq: Mapped[int]
    event_type: Mapped[str] = mapped_column(db.String(10))
    patient_ref: Mapped[str] = mapped_column(db.String(50))
    from_bed_id: Mapped[str | None] = mapped_column(db.String(20))
    to_bed_id: Mapped[str | None] = mapped_column(db.String(20))
    applied: Mapped[bool] = mapped_column(default=False)
    anomaly: Mapped[str | None] = mapped_column(db.String(200))
    received_at = mapped_column(Timestamp, default=lambda: clock.utcnow())


    def to_dict(self):
        return {
            "source_system": self.source_system,
            "source_seq": self.source_seq,
            "event_type": self.event_type,
            "patient_ref": self.patient_ref,
            "from_bed_id": self.from_bed_id,
            "to_bed_id": self.to_bed_id,
            "applied": self.applied,
            "anomaly": self.anomaly,
            "received_at": clock.iso(self.received_at),
        }

class Override(db.Model):
    __tablename__ = "overrides"

    id: Mapped[int] = mapped_column(primary_key=True)

    action: Mapped[str] = mapped_column(db.String(100))

    stale_sources: Mapped[str] = mapped_column(db.String(200))

    confirmed_by: Mapped[str] = mapped_column(db.String(50))

    reason: Mapped[str | None] = mapped_column(db.String(200))

    created_at = mapped_column(
        Timestamp,
        default=lambda: clock.utcnow()
    )

    def to_dict(self):
        return {
        "id": self.id,
        "action": self.action,
        "stale_sources": self.stale_sources,
        "confirmed_by": self.confirmed_by,
        "reason": self.reason,
        "created_at": clock.iso(self.created_at),
    }