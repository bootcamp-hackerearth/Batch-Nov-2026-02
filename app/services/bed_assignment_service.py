from datetime import datetime, timezone

from app.extensions import db
from app.models.bed import Bed
from app.models.bed_request import BedRequest
from app.models.bed_assignment import BedAssignment

from app.services.bed_compatibility import is_bed_compatible, ISOLATION_LEVELS
from app.services.priority import calculate_priority
from app.services.priority_queue import sort_requests_by_priority

from app.exceptions.assignment_exceptions import (
    RequestNotFoundError,
    InvalidRequestStateError,
    NoCompatibleBedError,
    BedAssignmentFailedError
)

class AssignmentService:
    
    @staticmethod
    def generate_assignment_id():
        assignments = BedAssignment.query.with_entities(
            BedAssignment.assignment_id
        ).all()

        if not assignments:
            return "ASN001"

        max_number = max(
            int(assignment_id.replace("ASN", ""))
            for (assignment_id,) in assignments
        )

        return f"ASN{max_number + 1:03d}"

    @staticmethod
    def find_compatible_beds(request, lock=False):
        query = Bed.query.filter_by(status="available")

        if lock:
            query = query.with_for_update()

        beds = query.all()

        compatible_beds = [
            bed for bed in beds
            if is_bed_compatible(bed, request)
        ]

        return sorted(
            compatible_beds,
            key=lambda bed: (
                    ISOLATION_LEVELS[bed.isolation_type.strip().lower()],bed.bed_id
                )
        )

    @staticmethod
    def view_compatible_beds(request_id):
        request = BedRequest.query.filter_by(
            request_id=request_id
        ).first()

        if request is None:
            raise RequestNotFoundError(request_id)

        if request.status != "pending":
            raise InvalidRequestStateError(
                request_id, request.status
            )

        beds = AssignmentService.find_compatible_beds(request)

        if not beds:
            raise NoCompatibleBedError(request_id)

        return beds

    @staticmethod
    def _perform_assignment(request, bed):
        request.priority_score = calculate_priority(request)

        bed.status = "reserved"
        bed.current_patient_ref = request.patient_ref
        bed.status_since = datetime.now(timezone.utc)

        request.status = "assigned"
        request.assigned_bed_id = bed.bed_id

        assignment = BedAssignment(
            assignment_id=AssignmentService.generate_assignment_id(),
            request_id=request.request_id,
            bed_id=bed.bed_id
        )

        db.session.add(assignment)

        return assignment

    @staticmethod
    def assign_bed_to_request(request_id):
        try:
            request = BedRequest.query.filter_by(
                request_id=request_id
            ).with_for_update().first()

            if request is None:
                raise RequestNotFoundError(request_id)

            if request.status != "pending":
                raise InvalidRequestStateError(
                    request_id, request.status
                )

            beds = AssignmentService.find_compatible_beds(
                request, lock=True
            )

            if not beds:
                raise NoCompatibleBedError(request_id)

            bed = beds[0]

            assignment = AssignmentService._perform_assignment(
                request, bed
            )

            db.session.commit()

            return {
                "request": request,
                "bed": bed,
                "assignment": assignment
            }

        except (
            RequestNotFoundError,
            InvalidRequestStateError,
            NoCompatibleBedError
        ):
            db.session.rollback()
            raise

        except Exception as error:
            db.session.rollback()
            raise BedAssignmentFailedError(str(error)) from error

    @staticmethod
    def assign_next_request():
        try:
            requests = BedRequest.query.filter_by(
                status="pending"
            ).with_for_update().all()

            for request in requests:
                request.priority_score = calculate_priority(request)

            queue = sort_requests_by_priority(requests)

            for request in queue:
                beds = AssignmentService.find_compatible_beds(
                    request, lock=True
                )

                if not beds:
                    continue

                bed = beds[0]

                assignment = AssignmentService._perform_assignment(
                    request, bed
                )

                db.session.commit()

                return {
                    "request": request,
                    "bed": bed,
                    "assignment": assignment
                }

            db.session.commit()
            return None

        except Exception as error:
            db.session.rollback()
            raise BedAssignmentFailedError(str(error)) from error

    @staticmethod
    def view_assignment_history():
        return BedAssignment.query.order_by(
            BedAssignment.assigned_at.desc()
        ).all()
