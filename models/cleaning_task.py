from datetime import datetime, timedelta

class Bed:
    def __init__(
        self,
        bed_id,
        ward,
        room,
        gender_rule,
        isolation_type,
        status,
        status_since
    ):
        self.bed_id = bed_id
        self.ward = ward
        self.room = room
        self.gender_rule = gender_rule
        self.isolation_type = isolation_type
        self.status = status
        self.status_since = datetime.fromisoformat(status_since)

    def update_status(self, new_status):
        self.status = new_status
        self.status_since = datetime.now()


class CleaningTask:
    def __init__(self, task_id, bed_id):
        self.task_id = task_id
        self.bed_id = bed_id
        self.created_at = datetime.now()
        self.due_at = self.created_at + timedelta(minutes=60)
        self.completed_at = None

    def complete(self):
        self.completed_at = datetime.now()

    def is_completed(self):
        return self.completed_at is not None

    def is_overdue(self):
        return not self.is_completed() and datetime.now() > self.due_at
