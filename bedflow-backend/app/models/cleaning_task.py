from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Timestamp
from app.utils import clock
from app.database.extensions import db

class CleaningTask(db.Model):

    __tablename__="cleaning_tasks"


    task_id:Mapped[int]=mapped_column(primary_key=True)
    bed_id:Mapped[str]=mapped_column(db.ForeignKey("beds.bed_id"),index=True)
    created_at = mapped_column(Timestamp)
    due_at = mapped_column(Timestamp)
    completed_at = mapped_column(Timestamp, nullable=True)

    def is_completed(self):
        return self.completed_at is not None

    def is_overdue(self):
        return not self.is_completed() and clock.utcnow() > self.due_at

    def to_dict(self):
        return {
            "task_id":self.task_id,
            "bed_id": self.bed_id,
            "created_at": clock.iso(self.created_at),
            "due_at": clock.iso(self.due_at),
            "completed_at": clock.iso(self.completed_at),
            "is_overdue": self.is_overdue(),
        }

    
