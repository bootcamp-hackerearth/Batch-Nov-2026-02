from sqlalchemy import select

from app.database.extensions import db
from app.models import BedAssignment
from app.services import bed_service, request_service
from app.services.compatibility import is_bed_compatible
from app.services.priority import calculate_priority
from app.services import bed_service, feed_service, request_service
from app.utils.errors import (
    BedAssignmentFailedError,
    ConflictError,
    InvalidRequestStateError,
    NoCompatibleBedError,
)


def find_compatible_beds(request):
    return [b for b in bed_service.list_beds(status="available") if is_bed_compatible(b, request)]


def compatible_beds_for(request_id):
    request = request_service.get_request(request_id)
    if request.status != "pending":
        raise InvalidRequestStateError(request_id, request.status)
    beds = find_compatible_beds(request)
    if not beds:
        raise NoCompatibleBedError(request_id)
    return beds


def _reserve(request, bed):
    bed_service.apply_status(bed, "reserved", request.patient_ref)
    request.priority_score = calculate_priority(request)
    request.status = "assigned"
    request.assigned_bed_id = bed.bed_id
    assignment = BedAssignment(request_id=request.request_id, bed_id=bed.bed_id)
    db.session.add(assignment)
    return assignment


def _lock_first_compatible(request, candidates):
    for candidate in candidates:
        bed = bed_service.get_bed(candidate.bed_id, lock=True)
        if is_bed_compatible(bed, request): 
            return bed
    return None


def assign_bed(request_id, data):
    try:
        feed_service.guard_stale_feed(data, f"assign request {request_id}")
        request = request_service.get_request(request_id, lock=True)
        if request.status != "pending":
            raise InvalidRequestStateError(request_id, request.status)

        if data.get("bed_id"): 
            bed = bed_service.get_bed(str(data["bed_id"]), lock=True)
            if not is_bed_compatible(bed, request):
                raise BedAssignmentFailedError(bed.bed_id)
        else:
            bed = _lock_first_compatible(request, find_compatible_beds(request))
            if bed is None:
                raise NoCompatibleBedError(request_id)

        assignment = _reserve(request, bed)
        db.session.commit()
        return assignment
    except Exception:
        db.session.rollback()
        raise


def assign_next_request(data=None):
    try:
        queue = request_service.priority_queue()
        data = data or {}
        feed_service.guard_stale_feed(data, "auto assignment")
        for queued in queue:
            request = request_service.get_request(queued.request_id, lock=True)
            if request.status != "pending":
                continue
            bed = _lock_first_compatible(request, find_compatible_beds(request))
            if bed is None:
                continue
            assignment = _reserve(request, bed)
            db.session.commit()
            return assignment
        raise ConflictError("No compatible bed available for any pending request.")
    except Exception:
        db.session.rollback()
        raise


def list_assignments():
    return db.session.scalars(select(BedAssignment).order_by(BedAssignment.assignment_id)).all()