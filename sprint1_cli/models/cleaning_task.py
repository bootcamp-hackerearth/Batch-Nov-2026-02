
from datetime import datetime, timedelta, timezone


class CleaningTask:

    def __init__(
        self,
        task_id,
        bed_id,
        created_at=None,
        due_at=None,
        completed_at=None
    ):
        self.task_id = task_id
        self.bed_id = bed_id

        self.created_at = (
            datetime.fromisoformat(created_at)
            if isinstance(created_at, str)
            else created_at or datetime.now(timezone.utc)
        )

        self.due_at = (
            datetime.fromisoformat(due_at)
            if isinstance(due_at, str)
            else due_at or self.created_at + timedelta(minutes=60)
        )

        self.completed_at = (
            datetime.fromisoformat(completed_at)
            if isinstance(completed_at, str)
            else completed_at
        )

    def complete(self):
        self.completed_at = datetime.now(timezone.utc)

    def is_completed(self):
        return self.completed_at is not None

    def is_overdue(self):
        return (
            not self.is_completed()
            and datetime.now(timezone.utc) > self.due_at
        )

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "bed_id": self.bed_id,
            "created_at": self.created_at.isoformat(),
            "due_at": self.due_at.isoformat(),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at else None
            )
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            task_id=data["task_id"],
            bed_id=data["bed_id"],
            created_at=data["created_at"],
            due_at=data["due_at"],
            completed_at=data.get("completed_at")
        )

