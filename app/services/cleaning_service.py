from datetime import datetime, timezone

from app.extensions import db
from app.models import Bed, CleaningTask

class CleaningService:

    @staticmethod
    def view_all_tasks():

        return CleaningTask.query.order_by(
            CleaningTask.created_at.desc()
        ).all()

    @staticmethod
    def view_pending_tasks():

        return CleaningTask.query.filter_by(
            completed_at=None
        ).order_by(
            CleaningTask.created_at.asc()
        ).all()

    @staticmethod
    def view_overdue_tasks():

        now = datetime.now(timezone.utc)

        return CleaningTask.query.filter(
            CleaningTask.completed_at.is_(None),
            CleaningTask.due_at < now
        ).order_by(
            CleaningTask.due_at.asc()
        ).all()

    @staticmethod
    def complete_cleaning(task_id):

        task = db.session.get(CleaningTask, task_id)

        if task is None:
            raise ValueError("Cleaning task not found.")

        if task.completed_at is not None:
            raise ValueError("Cleaning task is already completed.")

        bed = db.session.get(Bed, task.bed_id)

        if bed is None:
            raise ValueError("Bed not found.")

        if bed.status != "cleaning":
            raise ValueError(
                f"Cannot complete cleaning. Current bed status: {bed.status}."
            )

        try:
            now = datetime.now(timezone.utc)

            task.completed_at = now

            bed.status = "available"
            bed.current_patient_ref = None
            bed.status_since = now

            db.session.commit()

            return task, bed

        except Exception:
            db.session.rollback()
            raise
