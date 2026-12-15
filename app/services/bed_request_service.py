
from app.extensions import db
from app.models.bed_request import BedRequest


class BedRequestService:

    def create_request(self, data):

        required_fields = [
            "request_id",
            "patient_ref",
            "urgency",
            "requested_ward",
            "gender"
        ]

        for field in required_fields:
            if field not in data or data[field] in (None, ""):
                raise ValueError(f"{field} is required!")

        if BedRequest.query.get(data["request_id"]):
            raise ValueError("Request ID already exists!")

        urgency = data["urgency"]

        if isinstance(urgency, bool):
            raise ValueError("Invalid urgency!")

        if isinstance(urgency, int):
            if not 1 <= urgency <= 5:
                raise ValueError("Urgency must be between 1 and 5!")
        elif isinstance(urgency, str):
            if urgency.lower() not in BedRequest.VALID_URGENCY_LEVELS:
                raise ValueError("Invalid urgency level!")
            urgency = urgency.lower()
        else:
            raise ValueError("Invalid urgency type!")

        isolation = data.get("needs_isolation", "none")

        if not isinstance(isolation, str):
            raise ValueError("Invalid isolation requirement!")

        isolation = isolation.lower()

        if isolation not in BedRequest.VALID_ISOLATION_TYPES:
            raise ValueError("Invalid isolation requirement!")

        request = BedRequest(
            request_id=data["request_id"].strip(),
            patient_ref=data["patient_ref"].strip(),
            urgency=str(urgency),
            needs_isolation=isolation,
            requested_ward=data["requested_ward"].strip(),
            gender=data["gender"].strip().lower(),
            status="pending"
        )

        db.session.add(request)
        db.session.commit()

        return request.to_dict()

    def view_all_requests(self):

        requests = BedRequest.query.order_by(
            BedRequest.requested_at.asc()
        ).all()

        return [request.to_dict() for request in requests]

    def get_request(self, request_id):

        request = db.session.get(BedRequest, request_id)

        if request is None:
            raise ValueError("Bed request not found!")

        return request.to_dict()

    def update_request(self, request_id, data):

        request = db.session.get(BedRequest, request_id)

        if request is None:
            raise ValueError("Bed request not found!")

        if request.status != "pending":
            raise ValueError("Only pending requests can be updated!")

        if "urgency" in data:
            urgency = data["urgency"]

            if isinstance(urgency, bool):
                raise ValueError("Invalid urgency!")

            if isinstance(urgency, int):
                if not 1 <= urgency <= 5:
                    raise ValueError("Urgency must be between 1 and 5!")
            elif isinstance(urgency, str):
                if urgency.lower() not in BedRequest.VALID_URGENCY_LEVELS:
                    raise ValueError("Invalid urgency level!")
                urgency = urgency.lower()
            else:
                raise ValueError("Invalid urgency type!")

            request.urgency = str(urgency)

        if "needs_isolation" in data:
            isolation = data["needs_isolation"]

            if not isinstance(isolation, str):
                raise ValueError("Invalid isolation requirement!")

            isolation = isolation.lower()

            if isolation not in BedRequest.VALID_ISOLATION_TYPES:
                raise ValueError("Invalid isolation requirement!")

            request.needs_isolation = isolation

        if "requested_ward" in data:
            if not isinstance(data["requested_ward"], str) or not data["requested_ward"].strip():
                raise ValueError("Invalid requested ward!")

            request.requested_ward = data["requested_ward"].strip()

        if "gender" in data:
            if not isinstance(data["gender"], str) or not data["gender"].strip():
                raise ValueError("Invalid gender!")

            request.gender = data["gender"].strip().lower()

        db.session.commit()

        return request.to_dict()

    def cancel_request(self, request_id):

        request = db.session.get(BedRequest, request_id)

        if request is None:
            raise ValueError("Bed request not found!")

        if request.status != "pending":
            raise ValueError("Only pending requests can be cancelled!")

        request.status = "cancelled"

        db.session.commit()

        return request.to_dict()
