from datetime import timedelta

from sqlalchemy import select

from app.database.extensions import db
from app.models import CleaningTask
from app.utils import clock
from app.utils.errors import ConflictError, NotFoundError
from app.utils.validation import require_str


CLEANING_SLA=timedelta(minutes=60)

def open_task(bed_id):
    return db.session.scalar(
        select(CleaningTask).where(
            CleaningTask.bed_id==bed_id,
            CleaningTask.completed_at.is_(None)
        )
    )

def ensure_task(bed):
    task=open_task(bed.bed_id)

    if task is None:
        now=clock.utcnow()

        task=CleaningTask(
            bed_id=bed.bed_id,
            created_at=now,
            due_at=now+CLEANING_SLA
        )

        db.session.add(task)
    return task

def create_task(data):
    from app.services import bed_service

    bed = bed_service.get_bed(
        require_str(data, "bed_id", 20),
        lock=True
    )

    if bed.status != "cleaning":
        raise ConflictError("Bed must be in cleaning status.")

    existing = open_task(bed.bed_id)

    task = existing or ensure_task(bed)

    db.session.commit()

    return task, existing is None

def complete_task(task_id):
    from app.services import bed_service

    task = db.session.get(CleaningTask, task_id)
    if task is None:
        raise NotFoundError(f"Cleaning task not found: {task_id}")

    bed = bed_service.get_bed(task.bed_id, lock=True)
    db.session.refresh(task, with_for_update=True)

    if task.is_completed():
        raise ConflictError("Task already completed.")
    if bed.status != "cleaning":
        raise ConflictError(f"Bed is '{bed.status}', not in cleaning status.")

    task.completed_at = clock.utcnow()
    bed_service.apply_status(bed, "available")
    db.session.commit()
    return task


def list_tasks():
    return db.session.scalars(select(CleaningTask).order_by(CleaningTask.task_id)).all()


def overdue_tasks():
    return [task for task in list_tasks() if task.is_overdue()]

