
from datetime import datetime


class AdtEvent:
    def __init__(
        self,
        source_system,
        source_seq,
        event_type,
        patient_ref,
        from_bed_id=None,
        to_bed_id=None,
        received_at=None
    ):
        self.source_system = source_system
        self.source_seq = source_seq
        self.event_type = event_type
        self.patient_ref = patient_ref
        self.from_bed_id = from_bed_id
        self.to_bed_id = to_bed_id
        self.applied = False
        self.anomaly = None
        self.received_at = received_at or datetime.now()

    def __repr__(self):
        return (
            f"AdtEvent({self.source_system},"
            f"{self.source_seq},{self.event_type},"
            f"{self.patient_ref})"
        )

    def __eq__(self, value):
        if isinstance(value, AdtEvent):
            return (
                self.source_system == value.source_system
                and self.source_seq == value.source_seq
            )
        return False

    def to_dict(self):
        return {
            "source_system": self.source_system,
            "source_seq": self.source_seq,
            "event_type": self.event_type,
            "patient_ref": self.patient_ref,
            "from_bed_id": self.from_bed_id,
            "to_bed_id": self.to_bed_id,
            "applied": self.applied,
            "anomaly": self.anomaly,
            "received_at": (
                self.received_at.isoformat()
                if self.received_at else None
            )
        }

    @staticmethod
    def from_dict(data):
        event_type = data["event_type"]

        if event_type == "admit":
            event = AdmitEvent(
                data["source_system"],
                data["source_seq"],
                data["patient_ref"],
                data["to_bed_id"]
            )

        elif event_type == "discharge":
            event = DischargeEvent(
                data["source_system"],
                data["source_seq"],
                data["patient_ref"],
                data["from_bed_id"]
            )

        elif event_type == "transfer":
            event = TransferEvent(
                data["source_system"],
                data["source_seq"],
                data["patient_ref"],
                data["from_bed_id"],
                data["to_bed_id"]
            )

        else:
            raise ValueError(f"Unknown event type: {event_type}")

        event.applied = data.get("applied", False)
        event.anomaly = data.get("anomaly")

        received_at = data.get("received_at")

        if received_at:
            event.received_at = datetime.fromisoformat(received_at)

        return event


def find_bed(beds, bed_id):
    for bed in beds:
        if bed.bed_id == bed_id:
            return bed
    return None


class AdmitEvent(AdtEvent):

    def __init__(
        self,
        source_system,
        source_seq,
        patient_ref,
        to_bed_id
    ):
        super().__init__(
            source_system,
            source_seq,
            "admit",
            patient_ref,
            to_bed_id=to_bed_id
        )

    def apply_event(self, beds):

        bed = find_bed(beds, self.to_bed_id)

        if bed is None:
            self.anomaly = "Bed not found!"
            return False

        if any(
            b.status == "occupied"
            and b.current_patient_ref == self.patient_ref
            for b in beds
        ):
            self.anomaly = "Patient is already admitted to a bed"
            return False

        if bed.status not in ("available", "reserved"):
            self.anomaly = "Bed is not available for admission"
            return False

        bed.set_status("occupied", self.patient_ref)

        self.applied = True
        self.anomaly = None

        return True


class DischargeEvent(AdtEvent):

    def __init__(
        self,
        source_system,
        source_seq,
        patient_ref,
        from_bed_id
    ):
        super().__init__(
            source_system,
            source_seq,
            "discharge",
            patient_ref,
            from_bed_id=from_bed_id
        )

    def apply_event(self, beds):

        bed = find_bed(beds, self.from_bed_id)

        if bed is None:
            self.anomaly = "Bed not found!"
            return False

        if not (
            bed.status == "occupied"
            and self.patient_ref == bed.current_patient_ref
        ):
            self.anomaly = "Discharging without a valid admission"
            return False

        bed.set_status("cleaning")

        self.applied = True
        self.anomaly = None

        return True


class TransferEvent(AdtEvent):

    def __init__(
        self,
        source_system,
        source_seq,
        patient_ref,
        from_bed_id,
        to_bed_id
    ):
        super().__init__(
            source_system,
            source_seq,
            "transfer",
            patient_ref,
            from_bed_id=from_bed_id,
            to_bed_id=to_bed_id
        )

    def apply_event(self, beds):

        bed_fromid = find_bed(beds, self.from_bed_id)
        bed_toid = find_bed(beds, self.to_bed_id)

        if bed_fromid is None:
            self.anomaly = "Source bed not found!"
            return False

        if bed_toid is None:
            self.anomaly = "Destination bed not found!"
            return False

        if self.from_bed_id == self.to_bed_id:
            self.anomaly = "Source and destination beds cannot be the same"
            return False

        if not (
            bed_fromid.status == "occupied"
            and self.patient_ref == bed_fromid.current_patient_ref
        ):
            self.anomaly = "Transfer event without a valid admission"
            return False

        if bed_toid.status not in ("available", "reserved"):
            self.anomaly = "Destination bed is not available"
            return False

        bed_fromid.set_status("cleaning")
        bed_toid.set_status("occupied", self.patient_ref)

        self.applied = True
        self.anomaly = None

        return True
