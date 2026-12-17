from datetime import datetime, timezone

from app.extensions import db
from app.models import Bed, CleaningTask

class AdtEventProcessor:

    @staticmethod
    def process_event(event):
        now = datetime.now(timezone.utc)

        if event.event_type not in ("admit", "discharge", "transfer"):
            return f"Unsupported ADT event type: {event.event_type}"

        if event.event_type == "admit":

            bed = db.session.get(Bed, event.to_bed_id, with_for_update=True)

            if not bed:
                return "Destination bed does not exist."

            existing_bed = Bed.query.filter(
                Bed.current_patient_ref == event.patient_ref,
                Bed.status == "occupied",
                Bed.bed_id != bed.bed_id
            ).first()

            if existing_bed:
                return "Patient is already admitted to another bed."

            if bed.status not in ("available", "reserved"):
                return "Destination bed is not available."

            if (
                bed.status == "reserved"
                and bed.current_patient_ref != event.patient_ref
            ):
                return "Destination bed is reserved for another patient."

            bed.status = "occupied"
            bed.current_patient_ref = event.patient_ref
            bed.status_since = now

        elif event.event_type == "discharge":

            bed = db.session.get(Bed, event.from_bed_id, with_for_update=True)

            if not bed:
                return "Source bed does not exist."

            if (
                bed.status != "occupied"
                or bed.current_patient_ref != event.patient_ref
            ):
                return "Patient is not currently occupying the source bed."

            bed.status = "cleaning"
            bed.current_patient_ref = None
            bed.status_since = now

            cleaning_task = CleaningTask(
                bed_id=bed.bed_id
            )

            db.session.add(cleaning_task)

        elif event.event_type == "transfer":

            beds = {}
            for bed_id in sorted({event.from_bed_id, event.to_bed_id}):
                beds[bed_id] = db.session.get(Bed, bed_id, with_for_update=True)

            from_bed = beds[event.from_bed_id]
            to_bed = beds[event.to_bed_id]

            if not from_bed or not to_bed:
                return "Source or destination bed does not exist."

            if from_bed.bed_id == to_bed.bed_id:
                return "Source and destination beds cannot be the same."

            if (
                from_bed.status != "occupied"
                or from_bed.current_patient_ref != event.patient_ref
            ):
                return "Patient is not occupying the source bed."

            if to_bed.status not in ("available", "reserved"):
                return "Destination bed is not available."

            if (
                to_bed.status == "reserved"
                and to_bed.current_patient_ref != event.patient_ref
            ):
                return "Destination bed is reserved for another patient."

            from_bed.status = "cleaning"
            from_bed.current_patient_ref = None
            from_bed.status_since = now

            cleaning_task = CleaningTask(bed_id=from_bed.bed_id)

            db.session.add(cleaning_task)

            to_bed.status = "occupied"
            to_bed.current_patient_ref = event.patient_ref
            to_bed.status_since = now

        return None
