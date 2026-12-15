from datetime import datetime, timezone

from app.extensions import db
from app.models.bed import Bed


class BedService:

    VALID_STATUSES = [
        "available", "occupied", "reserved", "cleaning", "blocked"
    ]

    ALLOWED_TRANSITIONS = {
        "available": ["reserved", "blocked"],
        "reserved": ["occupied", "available", "blocked"],
        "occupied": ["cleaning"],
        "cleaning": ["available", "blocked"],
        "blocked": ["available"]
    }

    def add_bed(self, data):

        bed_id = data.get("bed_id")

        if db.session.get(Bed, bed_id):
            raise ValueError("Bed ID already exists!")

        bed = Bed(
            bed_id=bed_id,
            ward=data["ward"],
            room=data["room"],
            gender_rule=data.get("gender_rule", "any"),
            isolation_type=data.get("isolation_type", "none")
        )

        db.session.add(bed)
        db.session.commit()

        return bed

    def view_all_beds(self):

        return Bed.query.all()

    def search_bed(self, bed_id):

        return db.session.get(Bed, bed_id)

    def update_bed_status(self, bed_id, new_status, patient_ref=None):

        if new_status not in self.VALID_STATUSES:
            raise ValueError("Invalid bed status!")

        bed = self.search_bed(bed_id)

        if bed is None:
            raise ValueError("Bed not found!")

        old_status = bed.status

        if new_status not in self.ALLOWED_TRANSITIONS.get(old_status, []):
            raise ValueError(
                f"Cannot change status from {old_status} to {new_status}"
            )

        if new_status == "occupied" and not patient_ref:
            raise ValueError(
                "Patient reference is required for an occupied bed!"
            )

        bed.status = new_status

        if new_status in ("occupied", "reserved"):
            bed.current_patient_ref = patient_ref
        else:
            bed.current_patient_ref = None

        bed.status_since = datetime.now(timezone.utc).isoformat()

        db.session.commit()

        return bed

    def filter_bed_by_ward(self, ward):

        return Bed.query.filter(
            db.func.lower(Bed.ward) == ward.lower()
        ).all()

    def update_bed(self, bed_id, data):

        bed = self.search_bed(bed_id)

        if bed is None:
            raise ValueError("Bed not found!")

        new_ward = data.get("ward")
        new_room = data.get("room")
        new_gender = data.get("gender_rule")
        new_isolation = data.get("isolation_type")

        if new_ward:
            bed.ward = new_ward

        if new_room:
            bed.room = new_room

        if new_gender:
            if new_gender.lower() not in ["any", "male", "female"]:
                raise ValueError("Invalid gender rule!")
            bed.gender_rule = new_gender.lower()

        if new_isolation:
            if new_isolation.lower() not in [
                "none", "contact", "droplet", "airborne"
            ]:
                raise ValueError("Invalid isolation type!")
            bed.isolation_type = new_isolation.lower()

        db.session.commit()

        return bed

    def view_available_beds(self):

        return Bed.query.filter_by(status="available").all()

    def filter_bed_by_status(self, status):

        status = status.lower()

        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid bed status!")

        return Bed.query.filter_by(status=status).all()
