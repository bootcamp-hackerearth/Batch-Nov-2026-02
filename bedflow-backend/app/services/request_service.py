from sqlalchemy import select

from app.database.extensions import db
from app.models import BedRequest
from app.models.bed import ISOLATION_TYPES
from app.services.priority import calculate_priority, to_urgency_level
from app.services.priority_queue import sort_request_by_priority
from app.utils import clock
from app.utils.errors import RequestNotFoundError, ValidationError
from app.utils.validation import choice, require_str


def create_request(data):
    wards = data.get("approved_alternative_wards") or []
    if not isinstance(wards, list) or not all(isinstance(w, str) for w in wards):
        raise ValidationError("'approved_alternative_wards' must be a list of ward names.")
    try:
        urgency = to_urgency_level(data.get("urgency"))
        requested_at = clock.parse_iso(data["requested_at"]) if data.get("requested_at") else clock.utcnow()
    except ValueError as exc:
        raise ValidationError(str(exc))

    request = BedRequest(
        patient_ref=require_str(data, "patient_ref"),
        urgency=urgency,
        needs_isolation=choice(data.get("needs_isolation", "none"), ISOLATION_TYPES, "needs_isolation"),
        requested_ward=require_str(data, "requested_ward"),
        approved_alternative_wards=wards,
        gender=choice(data.get("gender"), ("male", "female"), "gender"),
        requested_at=requested_at,
        status="pending",
    )
    request.priority_score = calculate_priority(request)
    db.session.add(request)
    db.session.commit()
    return request


def get_request(request_id, lock=False):
    query = select(BedRequest).where(BedRequest.request_id == request_id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    request = db.session.scalar(query)
    if request is None:
        raise RequestNotFoundError(request_id)
    return request


def list_requests():
    return db.session.scalars(select(BedRequest).order_by(BedRequest.request_id)).all()


def priority_queue():
    pending = db.session.scalars(select(BedRequest).where(BedRequest.status == "pending")).all()
    now = clock.utcnow()
    for request in pending:
        request.priority_score = calculate_priority(request, now)
    db.session.commit()
    return sort_request_by_priority(pending)