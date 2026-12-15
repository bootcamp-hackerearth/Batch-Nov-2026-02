
from datetime import datetime, timedelta, timezone

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CleaningTask(db.Model):

    __tablename__ = "cleaning_tasks"

    task_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now
    )

    due_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: utc_now() + timedelta(minutes=60)
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    def complete(self):
        self.completed_at = utc_now()

    def is_completed(self):
        return self.completed_at is not None

    def is_overdue(self):
        return (
            not self.is_completed()
            and utc_now() > self.due_at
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
