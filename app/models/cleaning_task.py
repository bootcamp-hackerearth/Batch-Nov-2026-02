from datetime import datetime, timedelta
from app.extensions import db

class CleaningTask(db.Model):
    __tablename__ = "cleaning_tasks"

    task_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    bed_id = db.Column(
        db.String(20),
        db.ForeignKey("beds.bed_id"),
        nullable=False
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )
    due_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.utcnow() + timedelta(minutes=60)
    )
    status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'completed')",
            name="check_cleaning_task_status"
        ),
    )
