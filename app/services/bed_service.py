from datetime import datetime, timezone

from app.extensions import db
from app.models import Bed
from sqlalchemy.exc import IntegrityError

class BedService:

    @staticmethod
    def add_bed(bed_data):

        existing_bed = db.session.get(
            Bed,
            bed_data["bed_id"]
        )

        if existing_bed:
            raise ValueError("Bed ID already exists.")

        bed = Bed(
            bed_id=bed_data["bed_id"],
            ward=bed_data["ward"],
            room=bed_data["room"],
            gender_rule=bed_data.get("gender_rule", "any"),
            isolation_type=bed_data.get("isolation_type", "none"),
            status=bed_data.get("status", "available"),
            current_patient_ref=bed_data.get("current_patient_ref")
        )

        bed.status_since = datetime.now(timezone.utc)

        try:
            db.session.add(bed)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            raise ValueError("Bed ID already exists.")

        except Exception:
            db.session.rollback()
            raise

        return bed

    @staticmethod
    def view_all_beds():
        beds = Bed.query.order_by(Bed.bed_id).all()
        return beds

    @staticmethod
    def search_bed(bed_id):
        bed = db.session.get(Bed,bed_id)
        return bed

    @staticmethod
    def update_bed_status(bed_id, new_status, patient_ref=None):
        valid_statuses = Bed.STATUSES

        if new_status not in valid_statuses:
            raise ValueError("Invalid bed status.")

        bed = BedService.search_bed(bed_id)

        if bed is None:
            raise ValueError("Bed not found.")

        allowed_transitions = {
            "available": ["reserved", "blocked"],
            "reserved": ["occupied", "available", "blocked"],
            "occupied": ["cleaning"],
            "cleaning": ["available", "blocked"],
            "blocked": ["available"]
        }

        old_status = bed.status

        if new_status not in allowed_transitions.get(old_status, []):
            raise ValueError(
                f"Cannot change status from {old_status} to {new_status}."
            )

        if new_status in ("reserved", "occupied") and not patient_ref:
            raise ValueError(
                "Patient reference is required for reserved or occupied beds."
            )

        if old_status == "reserved" and new_status == "occupied":
            if bed.current_patient_ref != patient_ref:
                raise ValueError(
                    "Patient reference does not match the reservation."
                )

        if new_status in ("reserved", "occupied"):
            bed.current_patient_ref = patient_ref
        else:
            bed.current_patient_ref = None

        bed.status = new_status
        bed.status_since = datetime.now(timezone.utc)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return bed

    
    @staticmethod
    def update_bed(bed_id, bed_data):

        bed = BedService.search_bed(bed_id)

        if bed is None:
            raise ValueError("Bed not found.")

        if "ward" in bed_data:
            ward = bed_data["ward"].strip()

            if not ward:
                raise ValueError("Ward cannot be empty.")

            bed.ward = ward

        if "room" in bed_data:
            room = bed_data["room"].strip()

            if not room:
                raise ValueError("Room cannot be empty.")

            bed.room = room

        if "gender_rule" in bed_data:
            gender_rule = bed_data["gender_rule"].lower()

            if gender_rule not in ("any", "male", "female"):
                raise ValueError("Invalid gender rule.")

            bed.gender_rule = gender_rule

        if "isolation_type" in bed_data:
            isolation_type = bed_data["isolation_type"].lower()

            if isolation_type not in (
                "none", "contact", "droplet", "airborne"
            ):
                raise ValueError("Invalid isolation type.")

            bed.isolation_type = isolation_type

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return bed

    @staticmethod
    def filter_bed_by_ward(ward):
        beds = Bed.query.filter(
            db.func.lower(Bed.ward) == ward.strip().lower()
        ).order_by(Bed.bed_id).all()

        return beds

    
    @staticmethod
    def filter_bed_by_status(status):
        status = status.strip().lower()

        if status not in Bed.STATUSES:
            raise ValueError("Invalid bed status.")

        beds = Bed.query.filter_by(
            status=status
        ).order_by(Bed.bed_id).all()

        return beds

    @staticmethod
    def view_available_beds():
        beds = Bed.query.filter_by(
            status="available"
        ).order_by(Bed.bed_id).all()

        return beds

