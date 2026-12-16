from sqlalchemy.orm import Mapped, mapped_column

from app.database.extensions import db
from app.models.base import Timestamp
from app.utils import clock


STATUSES = ("available", "occupied", "reserved", "cleaning", "blocked")
GENDER_RULES = ("any", "male", "female")
ISOLATION_TYPES = ("none", "contact", "droplet", "airborne")


class Bed(db.Model):
    __tablename__="beds"

    bed_id: Mapped[str] = mapped_column(db.String(20),primary_key=True)
    ward:Mapped[str]=mapped_column(db.String(50), index=True)
    room:Mapped[str]=mapped_column(db.String(20))
    gender_rule:Mapped[str]=mapped_column(db.String(10),default="any")
    isolation_type:Mapped[str]=mapped_column(db.String(10),default="none")
    status: Mapped[str] = mapped_column(db.String(20), default="available", index=True)
    status_since = mapped_column(Timestamp, default=lambda: clock.utcnow())
    current_patient_ref: Mapped[str | None] = mapped_column(db.String(50))
    


    def set_status(self,status,patient_ref=None):

        if status not in STATUSES:
            raise ValueError(f"Unknown bed status: {status}")

        self.status=status

        self.current_patient_ref=patient_ref if status in ("occupied", "reserved") else None

        self.status_since = clock.utcnow()

    def to_dict(self):
        return {
        "bed_id": self.bed_id,
        "ward": self.ward,
        "room": self.room,
        "gender_rule": self.gender_rule,
        "isolation_type": self.isolation_type,
        "status": self.status,
        "status_since": clock.iso(self.status_since),
        "current_patient_ref": self.current_patient_ref,
        }