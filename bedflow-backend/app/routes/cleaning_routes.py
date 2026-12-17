from flask import Blueprint

from app.routes.common import body, ok
from app.services import cleaning_service

bp=Blueprint("cleaning",__name__)


@bp.post("/cleaning/tasks")
def create_task():
    task, created = cleaning_service.create_task(body())

    return ok(task, 201 if created else 200)

@bp.get("/cleaning/tasks")
def list_tasks():
    return ok(cleaning_service.list_tasks())


@bp.get("/cleaning/overdue")
def overdue():
    return ok(cleaning_service.overdue_tasks())


@bp.post("/cleaning/tasks/<int:task_id>/complete")
def complete(task_id):
    return ok(cleaning_service.complete_task(task_id))