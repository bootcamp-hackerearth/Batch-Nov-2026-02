from datetime import datetime, timezone
class Bed:

    STATUSES = (
        "available",
        "occupied",
        "reserved",
        "cleaning",
        "blocked"
    )

    def __init__(
        self,
        bed_id,
        ward,
        room,
        gender_rule="any",
        isolation_type="none",
        status="available",
        status_since=None,
        current_patient_ref=None
    ):

        self.bed_id = bed_id
        self.ward = ward
        self.room = room
        self.gender_rule = gender_rule
        self.isolation_type = isolation_type
        self.status = status
        self.status_since = (
            status_since or datetime.now(timezone.utc).isoformat()
        )
        self.current_patient_ref = current_patient_ref

    def set_status(self, status, patient_ref=None):

        if status not in self.STATUSES:
            raise ValueError(f"Unknown bed status: {status}")

        self.status = status

        if status in ("occupied", "reserved"):
            self.current_patient_ref = patient_ref
        else:
            self.current_patient_ref = None

        self.status_since = datetime.now(timezone.utc).isoformat()

    def to_dict(self):

        return {
            "bed_id": self.bed_id,
            "ward": self.ward,
            "room": self.room,
            "gender_rule": self.gender_rule,
            "isolation_type": self.isolation_type,
            "status": self.status,
            "status_since": self.status_since,
            "current_patient_ref": self.current_patient_ref
        }

    @classmethod
    def from_dict(cls, data):

        return cls(
            bed_id=data["bed_id"],
            ward=data["ward"],
            room=data["room"],
            gender_rule=data["gender_rule"],
            isolation_type=data["isolation_type"],
            status=data["status"],
            status_since=data["status_since"],
            current_patient_ref=data.get("current_patient_ref")
        )
