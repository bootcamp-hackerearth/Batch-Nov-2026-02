
from datetime import datetime, timezone

from app.extensions import db
from app.models.bed import Bed
from app.models.bed_request import BedRequest
from app.models.bed_assignment import Assignment


class AssignmentService:

    # Numeric urgency values for text-based urgency levels.
    URGENCY_MAP = {
        "low": 1,
        "medium": 2,
        "high": 4,
        "critical": 5
    }

    # A bed with a higher isolation capability can support
    # patients requiring a lower isolation level.
    ISOLATION_LEVELS = {
        "none": 0,
        "contact": 1,
        "droplet": 2,
        "airborne": 3
    }

    def calculate_priority(self, request):

        urgency = request.urgency

        if urgency.isdigit():
            urgency_value = int(urgency)
        else:
            urgency_value = self.URGENCY_MAP.get(urgency.lower())

        if urgency_value is None or not 1 <= urgency_value <= 5:
            raise ValueError("Invalid urgency level.")

        now = datetime.now(timezone.utc).replace(tzinfo=None)

        requested_at = request.requested_at

        if requested_at.tzinfo is not None:
            requested_at = requested_at.replace(tzinfo=None)

        wait_minutes = max(
            0,
            (now - requested_at).total_seconds() / 60
        )

        waiting_score = min(int(wait_minutes // 30), 20)

        return (urgency_value * 10) + waiting_score

    def is_compatible(self, bed, request):

        # Bed must be available.
        if bed.status != "available":
            return False

        # Check ward.
        if bed.ward.lower() != request.requested_ward.lower():
            return False

        # Check gender.
        if (
            bed.gender_rule.lower() != "any"
            and bed.gender_rule.lower() != request.gender.lower()
        ):
            return False

        # Check isolation compatibility.
        bed_level = self.ISOLATION_LEVELS.get(
            bed.isolation_type.lower()
        )

        request_level = self.ISOLATION_LEVELS.get(
            request.needs_isolation.lower()
        )

        if bed_level is None or request_level is None:
            return False

        if bed_level < request_level:
            return False

        return True

    def assign_request(self, request_id):

        try:
            # Find the request.
            bed_request = db.session.get(BedRequest, request_id)

            if not bed_request:
                raise ValueError("Bed request not found.")

            if bed_request.status != "pending":
                raise ValueError("Request is not pending.")

            # Calculate priority.
            priority_score = self.calculate_priority(bed_request)

            # Find available beds.
            available_beds = Bed.query.filter_by(
                status="available"
            ).order_by(Bed.bed_id).all()

            # Find a compatible bed.
            selected_bed = None

            for bed in available_beds:
                if self.is_compatible(bed, bed_request):
                    selected_bed = bed
                    break

            if not selected_bed:
                raise ValueError("No compatible available bed found.")

            # Reserve the bed for the patient.
            selected_bed.set_status(
                "reserved",
                bed_request.patient_ref
            )

            # Update the request.
            bed_request.assigned_bed_id = selected_bed.bed_id
            bed_request.status = "assigned"
            bed_request.priority_score = priority_score

            # Create assignment history.
            assignment = Assignment(
                request_id=bed_request.request_id,
                patient_ref=bed_request.patient_ref,
                bed_id=selected_bed.bed_id,
                status="reserved"
            )

            db.session.add(assignment)

            # Save everything together.
            db.session.commit()

            return {
                "message": "Bed assigned successfully.",
                "assignment": assignment.to_dict(),
                "bed": selected_bed.to_dict(),
                "request": bed_request.to_dict()
            }

        except Exception:
            db.session.rollback()
            raise

    def assign_next_request(self):

        pending_requests = BedRequest.query.filter_by(
            status="pending"
        ).all()

        if not pending_requests:
            raise ValueError("No pending requests found.")

        # Calculate priority for each pending request.
        for request in pending_requests:
            request.priority_score = self.calculate_priority(request)

        # Highest priority first; oldest request first for ties.
        pending_requests.sort(
            key=lambda request: (
                -request.priority_score,
                request.requested_at
            )
        )

        db.session.commit()

        # Assign the highest-priority request.
        return self.assign_request(
            pending_requests[0].request_id
        )

    def view_all_assignments(self):

        assignments = Assignment.query.order_by(
            Assignment.assignment_id.desc()
        ).all()

        return [
            assignment.to_dict()
            for assignment in assignments
        ]
