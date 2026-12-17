
from app.extensions import db
from app.models import ADTEvent, Bed
from app.services.patient_flow_service import PatientFlowService


class ADTService:

    @staticmethod
    def process_event(data):

        source_system = data.get("source_system")
        source_seq = data.get("source_seq")
        event_type = data.get("event_type")
        patient_ref = data.get("patient_ref")

        if not source_system or not patient_ref:
            return {
                "status": "error",
                "message": "Source system and patient reference are required"
            }, 400

        if isinstance(source_seq, bool) or not isinstance(source_seq, int) or source_seq <= 0:
            return {
                "status": "error",
                "message": "Source sequence must be a positive integer"
            }, 400

        if event_type not in ("admit", "discharge", "transfer"):
            return {
                "status": "error",
                "message": "Invalid ADT event type"
            }, 400

        duplicate = ADTEvent.query.filter_by(
            source_system=source_system,
            source_seq=source_seq
        ).first()

        if duplicate:
            return {
                "status": "error",
                "message": "Duplicate ADT event"
            }, 409

        last_event = ADTEvent.query.filter_by(
            source_system=source_system,
            status="processed"
        ).order_by(ADTEvent.source_seq.desc()).first()

        if last_event and source_seq != last_event.source_seq + 1:
            return {
                "status": "error",
                "message": f"Out-of-order event. Expected sequence {last_event.source_seq + 1}"
            }, 409

        bed_id = data.get("bed_id")
        destination_bed_id = data.get("destination_bed_id")

        if event_type == "admit" and not bed_id:
            return {
                "status": "error",
                "message": "Bed ID is required for admission"
            }, 400

        if event_type == "transfer" and not destination_bed_id:
            return {
                "status": "error",
                "message": "Destination bed ID is required for transfer"
            }, 400

        if event_type in ("discharge", "transfer"):
            source_bed = Bed.query.filter_by(
                current_patient_ref=patient_ref
            ).first()

            if not source_bed:
                return {
                    "status": "error",
                    "message": "Patient is not assigned to any bed"
                }, 404

            if event_type == "discharge":
                bed_id = source_bed.bed_id
            else:
                bed_id = source_bed.bed_id

        event = ADTEvent(
            source_system=source_system,
            source_seq=source_seq,
            event_type=event_type,
            patient_ref=patient_ref,
            bed_id=bed_id,
            destination_bed_id=destination_bed_id,
            status="pending"
        )

        try:
            db.session.add(event)
            db.session.flush()

            if event_type == "admit":
                result, status_code = PatientFlowService.admit_patient(
                    patient_ref,
                    data.get("gender"),
                    bed_id
                )

            elif event_type == "discharge":
                result, status_code = PatientFlowService.discharge_patient(
                    patient_ref
                )

            else:
                result, status_code = PatientFlowService.transfer_patient(
                    patient_ref,
                    destination_bed_id
                )

            if status_code >= 400:
                event.status = "rejected"
                db.session.commit()
                return result, status_code

            event.status = "processed"
            db.session.commit()

            return {
                "status": "success",
                "message": "ADT event processed successfully",
                "data": {
                    "event_id": event.event_id,
                    "source_system": source_system,
                    "source_seq": source_seq,
                    "event_type": event_type,
                    "patient_ref": patient_ref,
                    "event_status": event.status,
                    "patient_flow_result": result
                }
            }, 200

        except Exception:
            db.session.rollback()

            return {
                "status": "error",
                "message": "Failed to process ADT event"
            }, 500
