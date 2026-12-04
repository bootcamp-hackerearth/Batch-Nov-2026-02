from datetime import datetime


class BedAssignment:
    def __init__(
        self,
        assignment_id,
        request_id,
        bed_id,
        assigned_at=None,
    ):
        self.assignment_id = assignment_id
        self.request_id = request_id
        self.bed_id = bed_id
        self.assigned_at = assigned_at or datetime.now().isoformat(timespec="seconds")

    def to_dict(self):
        return {
            "assignment_id": self.assignment_id,
            "request_id": self.request_id,
            "bed_id": self.bed_id,
            
            "assigned_at": self.assigned_at,
           
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            assignment_id=data["assignment_id"],
            request_id=data["request_id"],
            bed_id=data["bed_id"],
           
            assigned_at=data.get("assigned_at"),
           
        )
