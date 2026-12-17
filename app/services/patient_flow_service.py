from datetime import datetime
from app.extensions import db
from app.models import Bed, Patient, CleaningTask

class PatientFlowService:

    @staticmethod
    def admit_patient(patient_ref, gender, bed_id):

        if not patient_ref or not bed_id:
            return {
                "status": "error",
                "message": "Patient reference and bed ID are required"
            }, 400

        if gender not in ("male", "female"):
            return {
                "status": "error",
                "message": "Invalid gender"
            }, 400

        bed = Bed.query.filter_by(bed_id=bed_id).first()

        if not bed:
            return {
                "status": "error",
                "message": "Bed not found"
            }, 404

        if bed.status not in ("available", "reserved"):
            return {
                "status": "error",
                "message": "Bed is not available for admission"
            }, 400

        if bed.current_patient_ref and bed.current_patient_ref != patient_ref:
            return {
                "status": "error",
                "message": "Bed is reserved for another patient"
            }, 400

        if bed.gender_rule not in ("any", gender):
            return {
                "status": "error",
                "message": "Patient gender is not compatible with this bed"
            }, 400

        existing_admission = Bed.query.filter_by(
            current_patient_ref=patient_ref
        ).first()

        if existing_admission:
            return {
                "status": "error",
                "message": "Patient is already admitted"
            }, 400

        patient = Patient.query.filter_by(
            patient_ref=patient_ref
        ).first()

        try:
            if patient and patient.gender != gender:
                return {
                    "status": "error",
                    "message": "Patient gender does not match existing record"
                }, 400

            if not patient:
                patient = Patient(
                    patient_ref=patient_ref,
                    gender=gender
                )
                db.session.add(patient)

            bed.status = "occupied"
            bed.current_patient_ref = patient_ref
            bed.status_since = datetime.utcnow()

            db.session.commit()

            return {
                "status": "success",
                "message": "Patient admitted successfully",
                "data": {
                    "patient_ref": patient_ref,
                    "bed_id": bed_id,
                    "gender": gender,
                    "bed_status": bed.status
                }
            }, 201

        except Exception:
            db.session.rollback()
            return {
                "status": "error",
                "message": "Patient admission failed"
            }, 500


    @staticmethod
    def discharge_patient(patient_ref):

        if not patient_ref:
            return {
                "status": "error",
                "message": "Patient reference is required"
            }, 400

        bed = Bed.query.filter_by(
            current_patient_ref=patient_ref
        ).first()

        if not bed:
            return {
                "status": "error",
                "message": "Patient is not currently admitted"
            }, 404

        try:
            bed.status = "cleaning"
            bed.current_patient_ref = None
            bed.status_since = datetime.utcnow()

            cleaning_task = CleaningTask(
                bed_id=bed.bed_id
            )

            db.session.add(cleaning_task)
            db.session.commit()

            return {
                "status": "success",
                "message": "Patient discharged successfully",
                "data": {
                    "patient_ref": patient_ref,
                    "bed_id": bed.bed_id,
                    "bed_status": bed.status,
                    "cleaning_task_id": cleaning_task.task_id,
                    "cleaning_status": cleaning_task.status,
                    "cleaning_deadline": cleaning_task.due_at.isoformat()
                }
            }, 200

        except Exception:
            db.session.rollback()

            return {
                "status": "error",
                "message": "Patient discharge failed"
            }, 500



    @staticmethod
    def transfer_patient(patient_ref, destination_bed_id):

        if not patient_ref or not destination_bed_id:
            return {
                "status": "error",
                "message": "Patient reference and destination bed ID are required"
            }, 400

        source_bed = Bed.query.filter_by(
            current_patient_ref=patient_ref
        ).first()

        if not source_bed:
            return {
                "status": "error",
                "message": "Patient is not currently admitted"
            }, 404

        destination_bed = Bed.query.filter_by(
            bed_id=destination_bed_id
        ).first()

        if not destination_bed:
            return {
                "status": "error",
                "message": "Destination bed not found"
            }, 404

        if source_bed.bed_id == destination_bed.bed_id:
            return {
                "status": "error",
                "message": "Source and destination beds cannot be the same"
            }, 400

        if destination_bed.status not in ("available", "reserved"):
            return {
                "status": "error",
                "message": "Destination bed is not available"
            }, 400

        if destination_bed.current_patient_ref and destination_bed.current_patient_ref != patient_ref:
            return {
                "status": "error",
                "message": "Destination bed is reserved for another patient"
            }, 400

        patient = Patient.query.filter_by(
            patient_ref=patient_ref
        ).first()

        if not patient:
            return {
                "status": "error",
                "message": "Patient record not found"
            }, 404

        if destination_bed.gender_rule not in ("any", patient.gender):
            return {
                "status": "error",
                "message": "Patient gender is not compatible with destination bed"
            }, 400

        try:
            old_bed_id = source_bed.bed_id

            source_bed.status = "cleaning"
            source_bed.current_patient_ref = None
            source_bed.status_since = datetime.utcnow()

            destination_bed.status = "occupied"
            destination_bed.current_patient_ref = patient_ref
            destination_bed.status_since = datetime.utcnow()

            cleaning_task = CleaningTask(
                bed_id=old_bed_id
            )

            db.session.add(cleaning_task)
            db.session.commit()

            return {
                "status": "success",
                "message": "Patient transferred successfully",
                "data": {
                    "patient_ref": patient_ref,
                    "source_bed": old_bed_id,
                    "source_bed_status": source_bed.status,
                    "destination_bed": destination_bed.bed_id,
                    "destination_bed_status": destination_bed.status,
                    "cleaning_task_id": cleaning_task.task_id
                }
            }, 200

        except Exception:
            db.session.rollback()

            return {
                "status": "error",
                "message": "Patient transfer failed"
            }, 500
