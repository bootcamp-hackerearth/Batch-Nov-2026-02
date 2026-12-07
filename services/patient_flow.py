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
        if event in self.events:
            return True
        else:
            return False

    def __iter__(self):
        return iter(self.events)

    def add(self, event):
        if event in self.events:
            raise DuplicateEventError(
                source_system=event.source_system,
                source_seq=event.source_seq
            )
        else:
            self.events.append(event)

    def find(self, source_system, source_seq):
        for val in self.events:
            if (
                source_system == val.source_system
                and source_seq == val.source_seq
                and val.applied is False
            ):
                return val        
        return None

    def pending(self, source_system, last_applied_seq):
        nextseq = last_applied_seq + 1
        while True:
            event = self.find(source_system,nextseq)
            if event:
                yield event
                nextseq += 1
            else:
                break

    def find_gaps(self,source_system,last_applied_seq):
        events_waiting = []
        for event in self.events:
            if (event.source_system == source_system and event.applied is False):
                events_waiting.append(event)

        if not events_waiting:
            return []

        highest_val = max(event.source_seq for event in events_waiting)
        existing = {event.source_seq for event in events_waiting}

        missing_events = []

        for val in range(last_applied_seq + 1,highest_val):
            if val not in existing:
                missing_events.append(val)

        return missing_events


class PatientFlowService:
    def __init__(self, beds, log):
        self.beds=beds
        self.log=log
        self.last_applied={}
        self.feed_state={}
        self.resend_requests=[]

        self.file_path=(Path(__file__).resolve().parent.parent / "data" / "patient_flow.json")
        self.load_patient_flow()

    def load_patient_flow(self):
        if not self.file_path.exists():
            self.file_path.parent.mkdir(parents=True,exist_ok=True)

            initial_data = {
                "events": [],
                "last_applied": {},
                "feed_state": {},
                "resend_requests": []
            }
            with open(self.file_path,"w") as file:
                json.dump(initial_data,file,indent=4)
            return
        
        with open(self.file_path,"r") as file:
            data = json.load(file)

        for event_data in data.get("events",[]):
            event = AdtEvent.from_dict(event_data)
            self.log.events.append(event)

        self.last_applied = data.get("last_applied",{})
        self.feed_state = data.get("feed_state",{})

        self.resend_requests = [
            tuple(item)
            for item in data.get("resend_requests",[])
        ]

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

        with open(self.file_path,"w") as file:
            json.dump(data,file,indent=4)

    
    def set_start(self, source_system, start_seq):
        source_system = source_system.strip()

        if source_system not in self.last_applied:
            self.last_applied[source_system] = start_seq - 1
            self.feed_state[source_system] = "ok"
            self.save_patient_flow()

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


    def process(self,source_system):
        events_applied = []

        for event in self.log.pending(source_system,self.last_applied[source_system]):
            try:
                event.apply_event(self.beds)
            except Exception as error:
                print(f"Failed to apply event {event.source_seq}: {error}")
                break
            
            self.last_applied[source_system] = event.source_seq
            events_applied.append(event)
        return events_applied

    def check_gaps(self,source_system):
        missing = self.log.find_gaps(source_system,self.last_applied[source_system])
        if missing:
            self.feed_state[source_system] = "degraded state"
            for seq in missing:
                pair = (source_system,seq)
                if pair not in self.resend_requests:
                    self.resend_requests.append(pair)
        else:
            self.feed_state[source_system] = "ok"
        return missing

    def handle(self, event):
        reason = self.receive(event)
        if reason:
            return f"ignored ({reason})"

        self.process(event.source_system)
        self.check_gaps(event.source_system)
        self.save_patient_flow()

        if event.applied:
            return "applied"
        else:
            return "held event"