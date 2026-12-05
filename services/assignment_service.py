
from .compatibility import is_bed_compatible
from .priority_queue import sort_requests_by_priority
from .priority import calculate_priority

from models.bed_assignment import BedAssignment
from storage.json_storage import load_data, save_data

from exceptions import (
    RequestNotFoundError,
    InvalidRequestStateError,
    NoCompatibleBedError,
    BedAssignmentFailedError,
)


class AssignmentService:

    def __init__(self, bed_service, request_service):
        self.bed_service = bed_service
        self.request_service = request_service
        self.assignments = []
        self.load_assignments()

    def load_assignments(self):
        data = load_data("bed_assignments.json")

        self.assignments = [
            BedAssignment.from_dict(item)
            for item in data
        ]

    def save_assignments(self):
        data = [
            assignment.to_dict()
            for assignment in self.assignments
        ]

        save_data("bed_assignments.json", data)

    def generate_assignment_id(self):

        if not self.assignments:
            return "ASN001"

        max_number = max(
            int(item.assignment_id.replace("ASN", ""))
            for item in self.assignments
        )

        return f"ASN{max_number + 1:03d}"

    def find_compatible_beds(self, request):

        self.bed_service.load_beds()

        compatible_beds = []

        for bed in self.bed_service.beds:

            if is_bed_compatible(bed, request):
                compatible_beds.append(bed)

        return compatible_beds

    def view_compatible_beds(self, request_id):

        self.request_service.load_requests()

        request = next(
            (
                item for item in self.request_service.requests
                if item.request_id == request_id
            ),
            None
        )

        if request is None:
            raise RequestNotFoundError(request_id)

        if request.status != "pending":
            raise InvalidRequestStateError(
                request_id,
                request.status
            )

        compatible_beds = self.find_compatible_beds(request)

        if not compatible_beds:
            raise NoCompatibleBedError(request_id)

        print("\n========== COMPATIBLE BEDS ==========")

        for bed in compatible_beds:
            print("------------------------------------")
            print(f"Bed ID      : {bed.bed_id}")
            print(f"Ward        : {bed.ward}")
            print(f"Room        : {bed.room}")
            print(f"Gender Rule : {bed.gender_rule}")
            print(f"Isolation   : {bed.isolation_type}")
            print(f"Status      : {bed.status}")

    def assign_bed_to_request(self, request_id):

        self.request_service.load_requests()

        request = next(
            (
                item for item in self.request_service.requests
                if item.request_id == request_id
            ),
            None
        )
        if request is None:
            raise RequestNotFoundError(request_id)

        if request.status != "pending":
            raise InvalidRequestStateError(
                request_id,
                request.status
            )
        request.priority_score = calculate_priority(request)
        compatible_beds = self.find_compatible_beds(request)
        if not compatible_beds:
            raise NoCompatibleBedError(request_id)
        compatible_beds.sort(key=lambda bed: bed.bed_id)
        selected_bed = compatible_beds[0]
        self.bed_service.update_bed_status(
            selected_bed.bed_id,
            "reserved",
            request.patient_ref
        )
        reserved_bed = self.bed_service.search_bed(
            selected_bed.bed_id
        )

        if (
        reserved_bed is None
        or reserved_bed.status != "reserved"
        or reserved_bed.current_patient_ref != request.patient_ref
    ):
          raise BedAssignmentFailedError(selected_bed.bed_id)
        request.status = "assigned"
        request.assigned_bed_id = reserved_bed.bed_id
        self.request_service.save_requests()
        self.load_assignments()
        assignment = BedAssignment(
            assignment_id=self.generate_assignment_id(),
            request_id=request.request_id,
            bed_id=reserved_bed.bed_id
        )

        self.assignments.append(assignment)

        self.save_assignments()
        print("\n========== BED ASSIGNMENT SUCCESSFUL ==========")
        print(f"Request ID : {request.request_id}")
        print(f"Patient    : {request.patient_ref}")
        print(f"Bed ID     : {reserved_bed.bed_id}")
        print(f"Ward       : {reserved_bed.ward}")
        print(f"Room       : {reserved_bed.room}")
        print(f"Priority   : {request.priority_score}")
        print(f"Bed Status : {reserved_bed.status}")
        print(f"Request    : {request.status}")

        return assignment
    def assign_next_request(self):
        self.request_service.update_priority_scores()
        self.request_service.load_requests()
        queue = sort_requests_by_priority(
            self.request_service.requests
        )

        if not queue:
            print("\nNo pending requests available.")
            return
        for request in queue:

            compatible_beds = self.find_compatible_beds(request)

            if not compatible_beds:
                continue

            print("\nSelected request from priority queue:")
            print(f"Request ID : {request.request_id}")
            print(f"Patient    : {request.patient_ref}")
            print(f"Priority   : {request.priority_score}")

            return self.assign_bed_to_request(request.request_id)

        print("\nNo compatible beds available for any pending requests.")
    def view_assignment_history(self):

        self.load_assignments()

        if not self.assignments:
            print("\nNo assignment history found.")
            return

        print("\n========== ASSIGNMENT HISTORY ==========")

        for item in self.assignments:
            print("----------------------------------------")
            print(f"Assignment ID : {item.assignment_id}")
            print(f"Request ID    : {item.request_id}")
            print(f"Bed ID        : {item.bed_id}")
            print(f"Assigned At   : {item.assigned_at}")
