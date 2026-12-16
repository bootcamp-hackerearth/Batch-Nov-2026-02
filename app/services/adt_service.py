from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.adt_event import AdtEvent
from app.models.adt_source import AdtSource
from app.models.adt_resend_request import AdtResendRequest
from app.models.bed import Bed
from app.models.cleaning_task import CleaningTask

def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

class AdtService:
    
    def parse_event_time(self, value):
        if not value:
            raise ValueError("Event time is required")

        accepted_formats = [
            "%d-%m-%Y %H:%M",
            "%d-%m-%Y %I:%M %p",
            "%Y-%m-%d %H:%M"
        ]

        for date_format in accepted_formats:
            try:
                return datetime.strptime(value, date_format)
            except ValueError:
                continue

        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(
                "Invalid event time. Use DD-MM-YYYY HH:MM"
            )
    def configure_source(self, source_system, start_seq=1):
        source_system = source_system.strip()
        if not source_system:
            raise ValueError("Source system is required!")
        if start_seq <= 0:
            raise ValueError("Starting sequence must be positive!")
        existing = db.session.get(AdtSource, source_system)
        if existing:
            raise ValueError("ADT source is already configured!")
        source = AdtSource(
            source_system=source_system,
            last_applied_seq=start_seq - 1,
            feed_state="ok"
        )
        db.session.add(source)
        db.session.commit()
        return source

    def receive_event(self, data):
        required_fields = [
            "source_system",
            "source_seq",
            "event_type",
            "patient_ref",
            "event_time"
        ]
        for field in required_fields:
            if field not in data or data[field] in (None, ""):
                raise ValueError(f"{field} is required!")
        
        data["event_time"] = self.parse_event_time(
                data["event_time"]
            ).isoformat()
        source_system = str(data["source_system"]).strip()
        patient_ref = str(data["patient_ref"]).strip()
        event_type = str(data["event_type"]).strip().lower()
        if not source_system or not patient_ref:
            raise ValueError(
                "Source system and patient reference cannot be empty!"
            )

        if event_type not in ("admit", "discharge", "transfer"):
            raise ValueError("Invalid event type!")
        try:
            source_seq = int(data["source_seq"])
            if source_seq <= 0:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError(
                "Source sequence must be a positive integer!"
            )
        try:
            event_time = datetime.fromisoformat(
                str(data["event_time"]).replace("Z", "+00:00")
            ).isoformat()
        except ValueError:
            raise ValueError("Invalid event_time format!")
        source = db.session.get(AdtSource, source_system)

        if source is None:
            raise ValueError(
                "ADT source is not configured!"
            )
        event = AdtEvent(
            source_system=source_system,
            source_seq=source_seq,
            event_type=event_type,
            patient_ref=patient_ref,
            from_bed_id=data.get("from_bed_id"),
            to_bed_id=data.get("to_bed_id"),
            event_time=event_time,
            received_at=datetime.now(timezone.utc).isoformat(),
            applied=False,
            processing_status="received",
            anomaly=None
        )
        try:
            db.session.add(event)
            source.last_received_at = utc_now()
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            existing_event = AdtEvent.query.filter_by(
                source_system=source_system,
                source_seq=source_seq
            ).first()

            if existing_event is None:
                raise
            if existing_event.processing_status == "rejected":
                if existing_event.patient_ref != patient_ref:
                    raise ValueError(
                        "Patient reference does not match the rejected event!"
                    )
                if existing_event.event_type != event_type:
                    raise ValueError(
                        "Event type does not match the rejected event!"
                    )
                existing_event.from_bed_id = data.get("from_bed_id")
                existing_event.to_bed_id = data.get("to_bed_id")
                existing_event.event_time = event_time
                existing_event.processing_status = "received"
                existing_event.anomaly = None
                existing_event.applied = False
                source.last_received_at = utc_now()
                db.session.commit()
                self.process_pending(source_system)
                db.session.refresh(existing_event)
                return {
                    "message": (
                        "Event successfully processed"
                        if existing_event.processing_status == "applied"
                        else "Event retry rejected"
                        if existing_event.processing_status == "rejected"
                        else "Event is waiting for processing"
                    ),
                    "status": existing_event.processing_status,
                    "event": existing_event.to_dict()
                }
            return {
                "message": "Duplicate event ignored",
                "status": "duplicate"
            }
        resend_request = AdtResendRequest.query.filter_by(
            source_system=source_system,
            missing_seq=source_seq
        ).first()
        if resend_request:
            resend_request.status = "received"
            resend_request.received_at = utc_now()
            db.session.commit()
        self.process_pending(source_system)
        db.session.refresh(event)
        if event.processing_status == "rejected":
            status = "rejected"
            message = "Event rejected"
        elif event.processing_status == "applied":
            status = "applied"
            message = "Event successfully processed"
        elif event.source_seq > self.get_last_applied_sequence(
            source_system
        ) + 1:
            status = "held"
            message = "Event held because a previous sequence is missing"

            event.processing_status = "held"
            db.session.commit()
        else:
            status = "received"
            message = "Event received but not yet processed"
        return {
            "message": message,
            "status": status,
            "event": event.to_dict()
        }
    def get_last_applied_sequence(self, source_system):
        source = db.session.get(AdtSource, source_system)
        if source is None:
            raise ValueError("ADT source is not configured!")
        return source.last_applied_seq
    def process_pending(self, source_system):
        while True:
            source = db.session.get(AdtSource, source_system)
            if source is None:
                raise ValueError("ADT source is not configured!")
            next_seq = source.last_applied_seq + 1
            event = AdtEvent.query.filter_by(
                source_system=source_system,
                source_seq=next_seq,
                applied=False
            ).first()
            if event is None:
                break
            event_id = event.event_id
            try:
                self.apply_event(event)
                event.applied = True
                event.processing_status = "applied"
                event.anomaly = None
                source.last_applied_seq = event.source_seq
                db.session.commit()
            except ValueError as error:
                db.session.rollback()
                event = db.session.get(AdtEvent, event_id)
                event.processing_status = "rejected"
                event.applied = False
                event.anomaly = str(error)
                db.session.commit()
                break
            except Exception:
                db.session.rollback()
                raise
        self.check_gaps(source_system)


    def apply_event(self, event):
        if event.event_type == "admit":
            self.handle_admission(event)

        elif event.event_type == "discharge":
            self.handle_discharge(event)

        elif event.event_type == "transfer":
            self.handle_transfer(event)

    def handle_admission(self, event):
        if not event.to_bed_id:
            raise ValueError("Destination bed ID is required!")
        bed = db.session.get(Bed, event.to_bed_id)
        if bed is None:
            raise ValueError("Admission bed not found!")
        if bed.status == "reserved":
            if bed.current_patient_ref != event.patient_ref:
                raise ValueError("Reserved bed belongs to another patient!")
        elif bed.status != "available":
            raise ValueError("Admission bed is not available!")
        existing_bed = Bed.query.filter(
            Bed.current_patient_ref == event.patient_ref,
            Bed.status == "occupied"
        ).first()
        if existing_bed:
            raise ValueError("Patient is already admitted to a bed!")
        bed.set_status("occupied", event.patient_ref)

    def handle_discharge(self, event):
        if not event.from_bed_id:
            raise ValueError("Origin bed ID is required!")
        bed = db.session.get(Bed, event.from_bed_id)
        if bed is None:
            raise ValueError("Discharge bed not found!")
        if bed.status != "occupied":
            raise ValueError("Discharge bed is not occupied!")
        if bed.current_patient_ref != event.patient_ref:
            raise ValueError("Patient does not match the occupied bed!")
        bed.set_status("cleaning")
        self.create_cleaning_task(bed.bed_id)

    def handle_transfer(self, event):
        if not event.from_bed_id or not event.to_bed_id:
            raise ValueError("Both origin and destination bed IDs are required!")
        if event.from_bed_id == event.to_bed_id:
            raise ValueError("Origin and destination beds must be different!")
        origin_bed = db.session.get(Bed, event.from_bed_id)
        destination_bed = db.session.get(Bed, event.to_bed_id)
        if origin_bed is None or destination_bed is None:
            raise ValueError("Origin or destination bed not found!")
        if origin_bed.status != "occupied":
            raise ValueError("Origin bed is not occupied!")
        if origin_bed.current_patient_ref != event.patient_ref:
            raise ValueError("Patient does not match origin bed!")
        if destination_bed.status == "reserved":
            if destination_bed.current_patient_ref != event.patient_ref:
                raise ValueError("Destination bed belongs to another patient!")
        elif destination_bed.status != "available":
            raise ValueError("Destination bed is not available!")
        origin_bed.set_status("cleaning")
        self.create_cleaning_task(origin_bed.bed_id)
        destination_bed.set_status("occupied", event.patient_ref)
    def create_cleaning_task(self, bed_id):
        existing_task = CleaningTask.query.filter_by(
            bed_id=bed_id,
            completed_at=None
        ).first()
        if existing_task:
            return existing_task
        task = CleaningTask(bed_id=bed_id)
        db.session.add(task)
        return task
    def find_missing_sequences(self, source_system):
        last_seq = self.get_last_applied_sequence(source_system)
        events = AdtEvent.query.filter_by(
            source_system=source_system,
            applied=False
        ).all()
        if not events:
            return []
        highest_seq = max(event.source_seq for event in events)
        existing_sequences = {
            event.source_seq for event in events
        }
        missing = []
        for sequence in range(last_seq + 1, highest_seq + 1):
            if sequence not in existing_sequences:
                missing.append(sequence)
        return missing
    def check_gaps(self, source_system):
        missing_sequences = self.find_missing_sequences(source_system)
        for sequence in missing_sequences:
            existing_request = AdtResendRequest.query.filter_by(
                source_system=source_system,
                missing_seq=sequence
            ).first()
            if existing_request is None:
                request = AdtResendRequest(
                    source_system=source_system,
                    missing_seq=sequence,
                    status="pending"
                )
                db.session.add(request)
        source = db.session.get(AdtSource, source_system)
        if missing_sequences:
            source.feed_state = "degraded"
        else:
            source.feed_state = "ok"
        db.session.commit()
        return missing_sequences

    def check_stale_feeds(self):
        sources = AdtSource.query.all()
        current_time = utc_now()

        for source in sources:
            if source.last_received_at is None:
                source.feed_state = "stale"
                continue

            elapsed_time = current_time - source.last_received_at

            if elapsed_time > timedelta(minutes=10):
                source.feed_state = "stale"
            elif source.feed_state != "degraded":
                source.feed_state = "ok"

        db.session.commit()
        
    def get_feed_status(self):
        self.check_stale_feeds()

        sources = AdtSource.query.all()

        result = []

        for source in sources:
            result.append({
                "source_system": source.source_system,
                "feed_state": source.feed_state,
                "last_applied_seq": source.last_applied_seq,
                "last_received_at": (
                    source.last_received_at.isoformat()
                    if source.last_received_at else None
                )
            })

        return result
        
    
    