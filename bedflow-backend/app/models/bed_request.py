from sqlalchemy.orm import Mapped,mapped_column

from app.database.extensions import db
from app.models.base import Timestamp
from app.utils import clock

class BedRequest(db.Model):
    __tablename__="bed_requests"


    request_id:Mapped[int]=mapped_column(primary_key=True)
    patient_ref:Mapped[str]=mapped_column(db.String(50))
    urgency: Mapped[int]
    needs_isolation: Mapped[str] = mapped_column(db.String(10), default="none")
    requested_ward: Mapped[str] = mapped_column(db.String(50))
    approved_alternative_wards = mapped_column(db.JSON, default=list)
    gender: Mapped[str] = mapped_column(db.String(10))
    requested_at = mapped_column(Timestamp, default=lambda: clock.utcnow())
    assigned_bed_id: Mapped[str | None] = mapped_column(db.ForeignKey("beds.bed_id"))
    status: Mapped[str] = mapped_column(db.String(10), default="pending", index=True)
    priority_score: Mapped[int | None]


    def to_dict(self):
        return{
            "request_id": self.request_id,
            "patient_ref": self.patient_ref,
            "urgency": self.urgency,
            "needs_isolation": self.needs_isolation,
            "requested_ward": self.requested_ward,
            "approved_alternative_wards": self.approved_alternative_wards or [],
            "gender": self.gender,
            "requested_at": clock.iso(self.requested_at),
            "assigned_bed_id": self.assigned_bed_id,
            "status": self.status,
            "priority_score": self.priority_score,
        }


class BedAssignment(db.Model):
    __tablename__="bed_assignments"


    assignment_id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[int] = mapped_column(db.ForeignKey("bed_requests.request_id"), unique=True)
    bed_id: Mapped[str] = mapped_column(db.ForeignKey("beds.bed_id"))
    assigned_at = mapped_column(Timestamp, default=lambda: clock.utcnow())

    def to_dict(self):
        return {
            "assignment_id": self.assignment_id,
            "request_id": self.request_id,
            "bed_id": self.bed_id,
            "assigned_at": clock.iso(self.assigned_at),
        }
