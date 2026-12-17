
from datetime import datetime
from app.extensions import db
from app.models import BedRequest, Patient, Bed


class BedRequestService:

    @staticmethod
    def create_request(data):
        patient_ref = data.get("patient_ref")
        urgency = data.get("urgency")
        required_ward = data.get("required_ward")
        isolation_type = data.get("isolation_type", "none")

        if not patient_ref or urgency is None or not required_ward:
            return {
                "status": "error",
                "message": "Patient reference, urgency and required ward are required"
            }, 400

        if isinstance(urgency, bool) or not isinstance(urgency, int) or urgency < 1 or urgency > 5:
            return {
                "status": "error",
                "message": "Urgency must be an integer between 1 and 5"
            }, 400

        if isolation_type not in ("none", "contact", "droplet", "airborne"):
            return {
                "status": "error",
                "message": "Invalid isolation type"
            }, 400

        patient = Patient.query.filter_by(patient_ref=patient_ref).first()

        if not patient:
            return {
                "status": "error",
                "message": "Patient not found"
            }, 404

        request_record = BedRequest(
            patient_ref=patient_ref,
            urgency=urgency,
            required_ward=required_ward,
            isolation_type=isolation_type,
            status="waiting",
            requested_at=datetime.utcnow()
        )

        try:
            db.session.add(request_record)
            db.session.commit()

            return {
                "status": "success",
                "message": "Bed request created successfully",
                "data": {
                    "request_id": request_record.request_id,
                    "patient_ref": request_record.patient_ref,
                    "urgency": request_record.urgency,
                    "required_ward": request_record.required_ward,
                    "isolation_type": request_record.isolation_type,
                    "status": request_record.status
                }
            }, 201

        except Exception:
            db.session.rollback()
            return {
                "status": "error",
                "message": "Failed to create bed request"
            }, 500

    @staticmethod
    def calculate_priority(request_record):
        current_time = datetime.utcnow()

        wait_minutes = (
            current_time - request_record.requested_at
        ).total_seconds() / 60

        priority = (
            request_record.urgency * 10
            + min(wait_minutes / 30, 20)
        )

        return round(priority, 2)

    @staticmethod
    def get_waiting_requests():
        requests = BedRequest.query.filter_by(
            status="waiting"
        ).all()

        requests.sort(
            key=BedRequestService.calculate_priority,
            reverse=True
        )

        result = []

        for request_record in requests:
            result.append({
                "request_id": request_record.request_id,
                "patient_ref": request_record.patient_ref,
                "urgency": request_record.urgency,
                "required_ward": request_record.required_ward,
                "isolation_type": request_record.isolation_type,
                "priority": BedRequestService.calculate_priority(request_record),
                "status": request_record.status
            })

        return {
            "status": "success",
            "data": result
        }, 200




    @staticmethod
    def assign_bed(request_id):
        try:
            request_record = BedRequest.query.filter_by(
                request_id=request_id
            ).with_for_update().first()

            if not request_record:
                return {
                    "status": "error",
                    "message": "Bed request not found"
                }, 404

            if request_record.status != "waiting":
                return {
                    "status": "error",
                    "message": "Bed request is not waiting"
                }, 400

            patient = Patient.query.filter_by(
                patient_ref=request_record.patient_ref
                ).with_for_update().first()

            if not patient:
                return {
                    "status": "error",
                    "message": "Patient not found"
                }, 404

            occupied_bed = Bed.query.filter_by(
                current_patient_ref=patient.patient_ref
            ).first()

            if occupied_bed:
                return {
                    "status": "error",
                    "message": "Patient is already occupying a bed"
                }, 400

            active_request = BedRequest.query.filter(
                BedRequest.patient_ref == patient.patient_ref,
                BedRequest.status == "assigned",
                BedRequest.request_id != request_record.request_id
            ).first()

            if active_request:
                return {
                    "status": "error",
                    "message": "Patient already has an assigned bed request"
                }, 400

            beds = Bed.query.filter_by(
                ward=request_record.required_ward,
                status="available"
            ).with_for_update().all()

            isolation_levels = {
                "none": 0,
                "contact": 1,
                "droplet": 2,
                "airborne": 3
            }

            suitable_bed = None

            for bed in beds:
                gender_match = (
                    bed.gender_rule == "any"
                    or bed.gender_rule == patient.gender
                )

                isolation_match = (
                    isolation_levels.get(bed.isolation_type, -1)
                    >= isolation_levels.get(request_record.isolation_type, 0)
                )

                if gender_match and isolation_match:
                    suitable_bed = bed
                    break

            if not suitable_bed:
                return {
                    "status": "error",
                    "message": "No suitable available bed found"
                }, 404

            suitable_bed.status = "reserved"
            suitable_bed.status_since = datetime.utcnow()

            request_record.status = "assigned"
            request_record.assigned_bed_id = suitable_bed.bed_id
            request_record.assigned_at = datetime.utcnow()

            db.session.commit()

            return {
                "status": "success",
                "message": "Bed assigned successfully",
                "data": {
                    "request_id": request_record.request_id,
                    "patient_ref": request_record.patient_ref,
                    "bed_id": suitable_bed.bed_id,
                    "bed_status": suitable_bed.status,
                    "request_status": request_record.status
                }
            }, 200

        except Exception:
            db.session.rollback()
            return {
                "status": "error",
                "message": "Failed to assign bed"
            }, 500




    @staticmethod
    def cancel_request(request_id):
        request_record = BedRequest.query.get(request_id)

        if not request_record:
            return {
                "status": "error",
                "message": "Bed request not found"
            }, 404

        if request_record.status == "cancelled":
            return {
                "status": "error",
                "message": "Bed request is already cancelled"
            }, 400

        if request_record.assigned_bed_id:
            bed = Bed.query.filter_by(
                bed_id=request_record.assigned_bed_id
             ).first()

        if (bed and bed.status == "occupied"
            and bed.current_patient_ref == request_record.patient_ref
            ):
            return {
                "status": "error",
                "message": "Cannot cancel request because patient has already been admitted"
            }, 400

        try:
            if request_record.assigned_bed_id:
                bed = Bed.query.filter_by(
                    bed_id=request_record.assigned_bed_id
                ).first()

                if (
                    bed
                    and bed.status == "reserved"
                    and bed.current_patient_ref is None
                ):
                    bed.status = "available"
                    bed.status_since = datetime.utcnow()

            request_record.status = "cancelled"

            db.session.commit()

            return {
                "status": "success",
                "message": "Bed request cancelled successfully",
                "data": {
                    "request_id": request_record.request_id,
                    "patient_ref": request_record.patient_ref,
                    "status": request_record.status,
                    "released_bed_id": request_record.assigned_bed_id
                }
            }, 200

        except Exception:
            db.session.rollback()
            return {
                "status": "error",
                "message": "Failed to cancel bed request"
            }, 500
