from flask import Blueprint

from app.routes.common import body, ok
from app.services import assignment_service

bp = Blueprint("assignments", __name__)


@bp.post("/requests/<int:request_id>/assign")
def assign(request_id):
    return ok(assignment_service.assign_bed(request_id, body(required=False)), 201)


@bp.post("/assignments/auto")
def auto_assign():
    return ok(assignment_service.assign_next_request(body(required=False)), 201)


@bp.get("/assignments")
def list_assignments():
    return ok(assignment_service.list_assignments())