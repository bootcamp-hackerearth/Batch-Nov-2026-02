
import json
from pathlib import Path
from datetime import datetime

from exceptions import DuplicateEventError
from models.adt_event import AdtEvent


class EventLog:

    def __init__(self):
        self.events = []

    def __len__(self):
        return len(self.events)

    def __contains__(self, event):
        return event in self.events

    def __iter__(self):
        return iter(self.events)

    def add(self, event):
        if event in self.events:
            raise DuplicateEventError(
                source_system=event.source_system,
                source_seq=event.source_seq
            )

        self.events.append(event)

    def find(self, source_system, source_seq):
        for event in self.events:
            if (
                event.source_system == source_system
                and event.source_seq == source_seq
                and event.applied is False
            ):
                return event

        return None

    def find_any(self, source_system, source_seq):
        for event in self.events:
            if (
                event.source_system == source_system
                and event.source_seq == source_seq
            ):
                return event

        return None

    def pending(self, source_system, last_applied_seq):

        next_seq = last_applied_seq + 1

        while True:

            event = self.find(source_system, next_seq)

            if event is None:
                break

            yield event
            next_seq += 1

    def find_gaps(self, source_system, last_applied_seq):

        events_waiting = [
            event
            for event in self.events
            if (
                event.source_system == source_system
                and event.applied is False
                and event.source_seq > last_applied_seq
            )
        ]

        if not events_waiting:
            return []

        highest_seq = max(
            event.source_seq
            for event in events_waiting
        )

        existing_sequences = {
            event.source_seq
            for event in events_waiting
        }

        missing_events = []

        for seq in range(last_applied_seq + 1, highest_seq):

            if seq not in existing_sequences:
                missing_events.append(seq)

        return missing_events


class PatientFlowService:

    def __init__(
        self,
        bed_service,
        log,
        cleaning_manager=None
    ):

        self.bed_service = bed_service
        self.log = log
        self.cleaning_manager = cleaning_manager

        self.last_applied = {}
        self.feed_state = {}
        self.resend_requests = []

        self.file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "patient_flow.json"
        )

        self.load_patient_flow()

    # --------------------------------------------------
    # LOAD PATIENT FLOW DATA
    # --------------------------------------------------

    def load_patient_flow(self):

        if not self.file_path.exists():

            self.file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            initial_data = {
                "events": [],
                "last_applied": {},
                "feed_state": {},
                "resend_requests": []
            }

            with open(self.file_path, "w") as file:
                json.dump(initial_data, file, indent=4)

            return

        with open(self.file_path, "r") as file:
            data = json.load(file)

        for event_data in data.get("events", []):

            event = AdtEvent.from_dict(event_data)

            # Avoid loading the same event twice.
            if event not in self.log.events:
                self.log.events.append(event)

        self.last_applied = data.get("last_applied", {})

        self.feed_state = data.get("feed_state", {})

        self.resend_requests = [
            tuple(item)
            for item in data.get("resend_requests", [])
        ]

    # --------------------------------------------------
    # SAVE PATIENT FLOW DATA
    # --------------------------------------------------

    def save_patient_flow(self):

        data = {
            "events": [
                event.to_dict()
                for event in self.log.events
            ],

            "last_applied": self.last_applied,

            "feed_state": self.feed_state,

            "resend_requests": [
                list(item)
                for item in self.resend_requests
            ]
        }

        with open(self.file_path, "w") as file:
            json.dump(data, file, indent=4)

    # --------------------------------------------------
    # CONFIGURE SOURCE SYSTEM
    # --------------------------------------------------

    def set_start(self, source_system, start_seq):

        source_system = source_system.strip()

        if source_system not in self.last_applied:

            self.last_applied[source_system] = start_seq - 1

            self.feed_state[source_system] = "ok"

            self.save_patient_flow()

    # --------------------------------------------------
    # RECEIVE ADT EVENT
    # --------------------------------------------------

    def receive(self, event):

        event.source_system = event.source_system.strip()
        event.patient_ref = event.patient_ref.strip()

        if event.from_bed_id:
            event.from_bed_id = event.from_bed_id.strip()

        if event.to_bed_id:
            event.to_bed_id = event.to_bed_id.strip()

        if event.source_system not in self.last_applied:
            return "source not configured"

        if event.source_seq <= self.last_applied[event.source_system]:
            return "already applied or older than start sequence"

        try:

            event.received_at = datetime.now()

            self.log.add(event)

        except DuplicateEventError:

            return "duplicate event"

        return None

    # --------------------------------------------------
    # CHECK EXISTING PENDING CLEANING TASK
    # --------------------------------------------------

    def has_pending_cleaning_task(self, bed_id):

        if self.cleaning_manager is None:
            return False

        for task in self.cleaning_manager.tasks:

            if (
                task.bed_id == bed_id
                and not task.is_completed()
            ):
                return True

        return False

    # --------------------------------------------------
    # CREATE CLEANING TASK
    # --------------------------------------------------

    def create_cleaning_task(self, event):

        if self.cleaning_manager is None:
            raise RuntimeError(
                "CleaningManager is not connected."
            )

        bed_id = event.from_bed_id

        if not bed_id:
            raise ValueError(
                "Source bed ID is required for cleaning."
            )

        bed = self.bed_service.search_bed(bed_id)

        if bed is None:
            raise ValueError(
                f"Cleaning bed {bed_id} was not found."
            )

        if bed.status != "cleaning":
            raise ValueError(
                f"Bed {bed_id} is not in cleaning status."
            )

        # Prevent duplicate pending cleaning tasks.
        if self.has_pending_cleaning_task(bed_id):
            print(
                f"Pending cleaning task already exists "
                f"for bed {bed_id}."
            )
            return

        self.cleaning_manager.create_task(bed_id)

        # Verify that the task was actually created.
        if not self.has_pending_cleaning_task(bed_id):
            raise RuntimeError(
                f"Cleaning task creation failed for bed {bed_id}."
            )

    # --------------------------------------------------
    # PROCESS ADT EVENTS IN SEQUENCE ORDER
    # --------------------------------------------------

    def process(self, source_system):

        events_applied = []

        if source_system not in self.last_applied:
            print("Source system is not configured.")
            return events_applied

        for event in self.log.pending(
            source_system,
            self.last_applied[source_system]
        ):

            # Save current bed states for rollback.
            previous_states = [
                (
                    bed,
                    bed.status,
                    bed.current_patient_ref,
                    bed.status_since
                )
                for bed in self.bed_service.beds
            ]

            try:

                # Apply the ADT event.
                success = event.apply_event(
                    self.bed_service.beds
                )

                if not success:

                    print(
                        f"Event {event.source_seq} "
                        f"was not applied: {event.anomaly}"
                    )

                    break

                # Save updated bed inventory.
                self.bed_service.save_beds()

                # Create cleaning tasks after successful
                # discharge or transfer events.
                if event.event_type in (
                    "discharge",
                    "transfer"
                ):

                    self.create_cleaning_task(event)

                # Update sequence only after processing succeeds.
                self.last_applied[source_system] = event.source_seq

                events_applied.append(event)

                # Save event history and sequence progress.
                self.save_patient_flow()

            except Exception as error:

                # Restore previous bed states.
                for (
                    bed,
                    old_status,
                    old_patient_ref,
                    old_status_since
                ) in previous_states:

                    bed.status = old_status

                    bed.current_patient_ref = old_patient_ref

                    bed.status_since = old_status_since

                event.applied = False

                # Restore bed JSON.
                try:

                    self.bed_service.save_beds()

                except Exception as save_error:

                    print(
                        "Could not restore bed inventory:",
                        save_error
                    )

                print(
                    f"Failed to process event "
                    f"{event.source_seq}: {error}"
                )

                break

        return events_applied

    # --------------------------------------------------
    # CHECK MISSING SEQUENCES
    # --------------------------------------------------

    def check_gaps(self, source_system):

        missing = self.log.find_gaps(
            source_system,
            self.last_applied[source_system]
        )

        if missing:

            self.feed_state[source_system] = "degraded state"

            for seq in missing:

                pair = (source_system, seq)

                if pair not in self.resend_requests:
                    self.resend_requests.append(pair)

        else:

            self.feed_state[source_system] = "ok"

        return missing

    # --------------------------------------------------
    # HANDLE ADT EVENT
    # --------------------------------------------------

    def handle(self, event):

        reason = self.receive(event)

        if reason:

            # Retry an existing event if it is pending.
            if reason == "duplicate event":

                existing_event = self.log.find(
                    event.source_system,
                    event.source_seq
                )

                if existing_event is None:

                    existing_event = self.log.find_any(
                        event.source_system,
                        event.source_seq
                    )

                if existing_event is None:
                    return "ignored (duplicate event)"

                if existing_event.applied:
                    return "ignored (event already applied)"

                self.process(event.source_system)

                self.check_gaps(event.source_system)

                self.save_patient_flow()

                if existing_event.applied:
                    return (
                        "duplicate input; existing stored "
                        "event was successfully applied"
                    )

                return (
                    "duplicate input; existing stored "
                    "event is still pending"
                )

            return f"ignored ({reason})"

        # Process events in sequence order.
        self.process(event.source_system)

        self.check_gaps(event.source_system)

        self.save_patient_flow()

        if event.applied:
            return "applied"

        return "held event"
