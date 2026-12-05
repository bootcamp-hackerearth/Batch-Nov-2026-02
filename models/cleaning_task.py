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

        # Record the task creation time in UTC
        if created_at is None:
            self.created_at = datetime.now(timezone.utc)
        else:
            self.created_at = self._parse_datetime(created_at)

        if due_at is None:
            self.due_at = self.created_at + timedelta(minutes=60)
        else:
            self.due_at = self._parse_datetime(due_at)

        if completed_at is None:
            self.completed_at = None
        else:
            self.completed_at = self._parse_datetime(completed_at)

    @staticmethod
    def _parse_datetime(value):
        """
        Convert an ISO datetime string into a timezone-aware datetime.
        """
        if isinstance(value, datetime):
            parsed = value
        else:
            parsed = datetime.fromisoformat(value)

        # Treat old timestamps without timezone as UTC
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc)

    def complete(self):
        """
        Mark the cleaning task as completed.
        """
        if self.completed_at is None:
            self.completed_at = datetime.now(timezone.utc)

    def is_completed(self):
        """
        Check whether cleaning is completed.
        """
        return self.completed_at is not None

    def is_overdue(self):
        """
        Check whether the task passed its deadline
        without being completed.
        """
        if self.is_completed():
            return False

        return datetime.now(timezone.utc) > self.due_at

    def to_dict(self):
        """
        Convert the cleaning task into a dictionary
        for JSON storage.
        """
        return {
            "task_id": self.task_id,
            "bed_id": self.bed_id,
            "created_at": self.created_at.isoformat(),
            "due_at": self.due_at.isoformat(),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at is not None
                else None
            )
        }

    @classmethod
    def from_dict(cls, data):
        """
        Reconstruct a CleaningTask object from JSON data.
        """
        return cls(
            task_id=data["task_id"],
            bed_id=data["bed_id"],
            created_at=data.get("created_at"),
            due_at=data.get("due_at"),
            completed_at=data.get("completed_at")
        )
