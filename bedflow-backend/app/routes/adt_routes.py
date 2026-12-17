from flask import Blueprint

from app.routes.common import body, ok
from app.services import adt_service, feed_service

bp = Blueprint("adt", __name__)


@bp.post("/adt/sources")
def register_source():
    source, created = adt_service.register_source(body())
    return ok(
        {"source_system": source.source_system, "last_applied_seq": source.last_applied_seq},
        201 if created else 200,
    )


@bp.post("/adt/events")
def receive_event():
    outcome, event = adt_service.receive_event(body())
    status = {"applied": 201, "held": 202, "duplicate": 200}[outcome]
    return ok(event.to_dict() if event else None, status, result=outcome)


@bp.get("/adt/events")
def list_events():
    return ok(adt_service.list_events())


@bp.get("/adt/feed-health")
def feed_health():
    return ok(feed_service.feed_health())


@bp.get("/adt/overrides")
def overrides():
    return ok(feed_service.list_overrides())