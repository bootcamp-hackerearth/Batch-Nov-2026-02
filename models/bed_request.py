from datetime import datetime

from typing import Any

class BedRequest:

    VALID_URGENCY_LEVELS = {
     "low",
    "medium",
    "high",
    "critical"
}
    VALID_ISOLATION_TYPES = {
    "none",
    "contact",
    "droplet",
    "airborne"
}

    def __init__(
               self,
    request_id: str,
    patient_ref: str,
    urgency: int | str,
    needs_isolation: str,
    requested_ward: str,
    gender: str,
    requested_at: str | None = None,
    assigned_bed_id: str | None = None,
    status: str = "pending",
    priority_score: int | None = None
    ):
        if not request_id or not request_id.strip():
            raise ValueError("requst ID cannot be empty")

        if not patient_ref or not patient_ref.strip():
            raise ValueError("patient ID cannot be empty")

        type(self)._validate_urgency(urgency)

        
        if needs_isolation.lower() not in self.VALID_ISOLATION_TYPES:
            raise ValueError("Invalid isolation requirement")

        if not requested_ward or not requested_ward.strip():
            raise ValueError("Requested ward cannot be empty")
        if not gender or not gender.strip():
            raise ValueError("Gender cannot be empty")

        if requested_at is None:
            requested_at = datetime.now().isoformat(timespec="seconds")
        else:
            datetime.fromisoformat(requested_at)


        self.request_id = request_id.strip()
        self.patient_ref = patient_ref.strip()
        self.urgency = urgency
        self.needs_isolation = needs_isolation.lower()
        self.requested_ward = requested_ward.strip()
        self.gender = gender.lower()
        self.requested_at = requested_at
        self.assigned_bed_id = assigned_bed_id
        self.status = status.lower()
        self.priority_score = priority_score

    def __str__(self):
        return (
        f"Request ID: {self.request_id}, "
        f"Patient: {self.patient_ref}, "
        f"Urgency: {self.urgency}, "
        f"Ward: {self.requested_ward}, "
        f"Gender: {self.gender}, "
        f"Isolation: {self.needs_isolation}, "
        f"Status: {self.status}"
    )


    @classmethod
    def _validate_urgency(cls,urgency:int|str)-> None:

            if isinstance(urgency,bool):
                raise ValueError("Invalid urgency")

            if isinstance(urgency,int):
                if not 1<=urgency <= 5:
                    raise ValueError("Urgency must be between 1 and 5")

            elif isinstance(urgency,str):
                if urgency.lower() not in cls.VALID_URGENCY_LEVELS:
                    raise ValueError("Invalid urgency level")

            else:
                raise ValueError("Invalid urgency type")    



    def to_dict(self) -> dict[str,Any]:


            return {
            "request_id": self.request_id,
            "patient_ref": self.patient_ref,
            "urgency": self.urgency,
            "needs_isolation": self.needs_isolation,
            "requested_ward": self.requested_ward,
            "gender": self.gender,
            "requested_at": self.requested_at,
            "assigned_bed_id": self.assigned_bed_id,
            "status": self.status,
            "priority_score": self.priority_score
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BedRequest":

            return cls(
            request_id=data["request_id"],
            patient_ref=data["patient_ref"],
            urgency=data["urgency"],
            needs_isolation=data.get(
                "needs_isolation",
                data.get("isolation_requirement")
            ),
            requested_ward=data.get(
                "requested_ward",
                data.get("ward")
            ),
            gender=data["gender"],
            requested_at=data.get("requested_at"),
            assigned_bed_id=data.get("assigned_bed_id"),
            status=data.get("status", "pending"),
            priority_score=data.get("priority_score")
        )

    def __str__(self) -> str:

            return (
            f"Request ID: {self.request_id}, "
            f"Patient: {self.patient_ref}, "
            f"Ward: {self.requested_ward}, "
            f"Urgency: {self.urgency}, "
            f"Status: {self.status}",
            f"Priority Score: {self.priority_score}"
        )