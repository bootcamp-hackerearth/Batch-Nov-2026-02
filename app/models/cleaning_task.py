from datetime import datetime, timedelta, timezone

from app.extensions import db

class CleaningTask(db.Model):
    __tablename__ = "cleaning_tasks"

    task_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    bed_id = db.Column(
        db.String(20),
        db.ForeignKey("bed.bed_id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    due_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False
    )

    completed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    def __init__(self, bed_id):
        self.bed_id = bed_id
        self.created_at = datetime.now(timezone.utc)
        self.due_at = self.created_at + timedelta(minutes=60)

    def is_completed(self):
        return self.completed_at is not None

    def is_overdue(self):

        if self.is_completed():
            return False

        due_at = self.due_at

        if due_at.tzinfo is None:
            due_at = due_at.replace(tzinfo=timezone.utc)

        return datetime.now(timezone.utc) > due_at
