from datetime import datetime
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.bed import Bed

class BedService:

    ALLOWED_TRANSITIONS = {
        "available": ["reserved", "blocked"],
        "reserved": ["occupied", "available", "blocked"],
        "occupied": ["cleaning"],
        "cleaning": ["available", "blocked"],
        "blocked": ["available"]
    }

    GENDER_RULES = ["any", "male", "female"]

    ISOLATION_TYPES = [
        "none",
        "contact",
        "droplet",
        "airborne"
    ]

    @staticmethod
    def _bed_to_dict(bed):
        return {
            "bed_id": bed.bed_id,
            "ward": bed.ward,
            "room": bed.room,
            "bay": bed.bay,
            "gender_rule": bed.gender_rule,
            "isolation_type": bed.isolation_type,
            "status": bed.status,
            "status_since": bed.status_since.isoformat(),
            "current_patient_ref": bed.current_patient_ref
        }

    @staticmethod
    def add_bed(data):
        required_fields = [
            "bed_id",
            "ward",
            "room",
            "bay"
        ]

        for field in required_fields:
            if not data.get(field):
                return {"error": f"{field} is required"}, 400

        gender_rule = data.get("gender_rule", "any").lower()
        isolation_type = data.get("isolation_type", "none").lower()
        status = data.get("status", "available").lower()

        if gender_rule not in BedService.GENDER_RULES:
            return {"error": "Invalid gender rule"}, 400

        if isolation_type not in BedService.ISOLATION_TYPES:
            return {"error": "Invalid isolation type"}, 400

        if status not in Bed.STATUSES:
            return {"error": "Invalid bed status"}, 400

        patient_ref = data.get("current_patient_ref")

        if status == "occupied" and not patient_ref:
            return {
                "error": "Patient reference is required for an occupied bed"
            }, 400

        if status not in ("occupied", "reserved"):
            patient_ref = None

        bed = Bed(
            bed_id=data["bed_id"].strip(),
            ward=data["ward"].strip(),
            room=data["room"].strip(),
            bay=data["bay"].strip(),
            gender_rule=gender_rule,
            isolation_type=isolation_type,
            status=status,
            current_patient_ref=patient_ref
        )

        try:
            db.session.add(bed)
            db.session.commit()

            return {
                "message": "Bed added successfully",
                "data": BedService._bed_to_dict(bed)
            }, 201

        except IntegrityError:
            db.session.rollback()

            return {
                "error": "Bed ID already exists or bed details are invalid"
            }, 400

    @staticmethod
    def get_all_beds():
        beds = Bed.query.order_by(Bed.bed_id).all()

        return {
            "message": "Beds retrieved successfully",
            "data": [BedService._bed_to_dict(bed) for bed in beds]
        }, 200

    @staticmethod
    def get_available_beds():
        beds = Bed.query.filter_by(
            status="available"
        ).order_by(Bed.bed_id).all()

        return {
            "message": "Available beds retrieved successfully",
            "data": [BedService._bed_to_dict(bed) for bed in beds]
        }, 200

    @staticmethod
    def search_bed(bed_id):
        bed = db.session.get(Bed, bed_id)

        if bed is None:
            return {"error": "Bed not found"}, 404

        return {
            "message": "Bed retrieved successfully",
            "data": BedService._bed_to_dict(bed)
        }, 200

    @staticmethod
    def get_beds_by_ward(ward):
        beds = Bed.query.filter(
            db.func.lower(Bed.ward) == ward.strip().lower()
        ).order_by(Bed.bed_id).all()

        return {
            "message": "Beds retrieved successfully",
            "data": [BedService._bed_to_dict(bed) for bed in beds]
        }, 200

    @staticmethod
    def get_beds_by_status(status):
        status = status.strip().lower()

        if status not in Bed.STATUSES:
            return {"error": "Invalid bed status"}, 400

        beds = Bed.query.filter_by(
            status=status
        ).order_by(Bed.bed_id).all()

        return {
            "message": "Beds retrieved successfully",
            "data": [BedService._bed_to_dict(bed) for bed in beds]
        }, 200

    @staticmethod
    def update_bed(bed_id, data):
        bed = db.session.get(Bed, bed_id)

        if bed is None:
            return {"error": "Bed not found"}, 404

        allowed_fields = [
            "ward",
            "room",
            "bay",
            "gender_rule",
            "isolation_type"
        ]

        for field in data:
            if field not in allowed_fields:
                return {
                    "error": f"Invalid field: {field}"
                }, 400

        if not data:
            return {"error": "No update data provided"}, 400

        for field, value in data.items():
            if not isinstance(value, str) or not value.strip():
                return {
                    "error": f"{field} cannot be empty"
                }, 400

            value = value.strip()

            if field == "gender_rule":
                value = value.lower()

                if value not in BedService.GENDER_RULES:
                    return {"error": "Invalid gender rule"}, 400

            if field == "isolation_type":
                value = value.lower()

                if value not in BedService.ISOLATION_TYPES:
                    return {"error": "Invalid isolation type"}, 400

            setattr(bed, field, value)

        try:
            db.session.commit()

            return {
                "message": "Bed information updated successfully",
                "data": BedService._bed_to_dict(bed)
            }, 200

        except IntegrityError:
            db.session.rollback()

            return {"error": "Invalid bed details"}, 400

    @staticmethod
    def update_bed_status(bed_id, new_status, patient_ref=None):
        bed = db.session.get(Bed, bed_id)

        if bed is None:
            return {"error": "Bed not found"}, 404

        new_status = new_status.strip().lower()

        if new_status not in Bed.STATUSES:
            return {"error": "Invalid bed status"}, 400

        old_status = bed.status

        allowed = BedService.ALLOWED_TRANSITIONS.get(old_status, [])

        if new_status not in allowed:
            return {
                "error": f"Cannot change status from {old_status} to {new_status}"
            }, 400

        if new_status == "occupied" and not patient_ref:
            return {
                "error": "Patient reference is required for an occupied bed"
            }, 400

        bed.status = new_status

        if new_status in ("occupied", "reserved"):
            bed.current_patient_ref = patient_ref
        else:
            bed.current_patient_ref = None

        bed.status_since = datetime.utcnow()

        try:
            db.session.commit()

            return {
                "message": "Bed status updated successfully",
                "data": {
                    "bed_id": bed.bed_id,
                    "old_status": old_status,
                    "new_status": bed.status,
                    "current_patient_ref": bed.current_patient_ref,
                    "status_since": bed.status_since.isoformat()
                }
            }, 200

        except IntegrityError:
            db.session.rollback()

            return {"error": "Unable to update bed status"}, 400
