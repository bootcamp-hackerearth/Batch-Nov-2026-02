
from app.extensions import db
from app.models.cleaning_task import CleaningTask


class CleaningService:

    def __init__(self, bed_service):
        self.bed_service = bed_service

    def create_task(self, bed_id, patient_ref=None):

        bed = self.bed_service.search_bed(bed_id)

        if bed is None:
            raise ValueError("Bed not found!")

        if bed.status != "cleaning":
            raise ValueError(
                "Cleaning task can only be created for a bed in cleaning status"
            )

        existing_task = CleaningTask.query.filter_by(
            bed_id=bed_id,
            completed_at=None
        ).first()

        if existing_task:
            return existing_task

        task = CleaningTask(bed_id=bed_id)

        try:
            db.session.add(task)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return task

    def complete_task(self, task_id):

        task = db.session.get(CleaningTask, task_id)

        if task is None:
            raise ValueError("Cleaning task not found!")

        if task.is_completed():
            raise ValueError("Task already completed!")

        bed = self.bed_service.search_bed(task.bed_id)

        if bed is None:
            raise ValueError("Bed not found!")

        if bed.status != "cleaning":
            raise ValueError("Bed is not in cleaning status!")

        try:
            self.bed_service.update_bed_status(
                task.bed_id,
                "available"
            )

            task.complete()
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return task

    def view_tasks(self):

        return CleaningTask.query.order_by(
            CleaningTask.task_id
        ).all()

    def check_overdue(self):

        tasks = CleaningTask.query.filter(
            CleaningTask.completed_at.is_(None)
        ).all()

        return [
            task for task in tasks
            if task.is_overdue()
        ]
