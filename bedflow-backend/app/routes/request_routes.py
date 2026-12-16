from flask import Blueprint

from app.routes.common import body, ok
from app.services import assignment_service, request_service

bp = Blueprint("requests", __name__)


@bp.post("/requests")
def create_request():
    return ok(request_service.create_request(body()), 201)


@bp.get("/requests")
def list_requests():
    return ok(request_service.list_requests())


@bp.get("/requests/queue")
def queue():
    return ok(request_service.priority_queue())


@bp.get("/requests/<int:request_id>")
def get_request(request_id):
    return ok(request_service.get_request(request_id))


@bp.get("/requests/<int:request_id>/compatible-beds")
def compatible_beds(request_id):
    return ok(assignment_service.compatible_beds_for(request_id))