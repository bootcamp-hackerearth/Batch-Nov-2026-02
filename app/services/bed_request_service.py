from app.extensions import db
from app.models.bed_request import BedRequest

from app.services.priority import calculate_priority
from app.services.priority_queue import sort_requests_by_priority

class RequestService:
    @staticmethod
    def generate_request_id():
        requests = BedRequest.query.with_entities(
            BedRequest.request_id
        ).all()

        if not requests:
            return "REQ001"

        max_number = max(
            int(request_id.replace("REQ", ""))
            for (request_id,) in requests
        )

        return f"REQ{max_number + 1:03d}"

    @staticmethod
    def create_request(
        patient_ref,
        urgency,
        needs_isolation,
        requested_ward,
        gender
    ):

        existing_request = BedRequest.query.filter(
            BedRequest.patient_ref == patient_ref,
            BedRequest.status.in_(("pending", "assigned"))
        ).first()

        if existing_request:
            raise ValueError(
                f"Patient '{patient_ref}' already has an active bed request."
            )

        request = BedRequest(
            request_id=RequestService.generate_request_id(),
            patient_ref=patient_ref,
            urgency=urgency,
            needs_isolation=needs_isolation,
            requested_ward=requested_ward,
            gender=gender
        )

        try:
            db.session.add(request)
            db.session.commit()

            return request

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def update_priority_scores():
        pending_requests = BedRequest.query.filter_by(
            status="pending"
        ).all()

        try:
            for request in pending_requests:
                request.priority_score = calculate_priority(request)

            db.session.commit()

            return pending_requests

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def get_priority_queue():

        RequestService.update_priority_scores()

        pending_requests = BedRequest.query.filter_by(
            status="pending"
        ).all()

        return sort_requests_by_priority(pending_requests)

    @staticmethod
    def get_all_requests():

        return BedRequest.query.order_by(
            BedRequest.requested_at.desc()
        ).all()

    @staticmethod
    def get_request_by_id(request_id):

        return BedRequest.query.filter_by(
            request_id=request_id
        ).first()
