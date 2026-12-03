
from models.compatibility import is_bed_compatible
from models.priority_queue import sort_requests_by_priority
from models.priority import calculate_priority

class AssignmentService:

    def __init__(self, bed_service, request_service):
        self.bed_service = bed_service
        self.request_service = request_service

    def find_compatible_beds(self, request):

        self.bed_service.load_beds()

        compatible_beds = []

        for bed in self.bed_service.beds:

           
            if (
                bed.status == "available"
                and is_bed_compatible(bed, request)
            ):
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
            print("\nRequest not found.")
            return

        if request.status != "pending":
            print("\nOnly pending requests can be checked.")
            return

        compatible_beds = self.find_compatible_beds(request)

        if not compatible_beds:
            print("\nNo compatible beds available.")
            return

        print("\n========== COMPATIBLE BEDS ==========")

        for bed in compatible_beds:
            print("------------------------------------")
            print(f"Bed ID      : {bed.bed_id}")
            print(f"Ward        : {bed.ward}")
            print(f"Room        : {bed.room}")
            print(f"Gender Rule : {bed.gender_rule}")
            print(f"Isolation   : {bed.isolation_type}")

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
            print("\nRequest not found.")
            return

        if request.status != "pending":
            print("\nRequest is not pending.")
            return

        
        
        request.priority_score = calculate_priority(request)

        compatible_beds = self.find_compatible_beds(request)

        if not compatible_beds:
            print("\nNo compatible beds available.")
            return

        
        compatible_beds.sort(key=lambda bed: bed.bed_id)
        selected_bed = compatible_beds[0]

        
        self.bed_service.update_bed_status(
            selected_bed.bed_id,
            "reserved"
        )

       
        request.status = "assigned"
        request.assigned_bed_id = selected_bed.bed_id

        self.request_service.save_requests()

        print("\n========== BED ASSIGNMENT SUCCESSFUL ==========")
        print(f"Request ID : {request.request_id}")
        print(f"Patient    : {request.patient_ref}")
        print(f"Bed ID     : {selected_bed.bed_id}")
        print(f"Ward       : {selected_bed.ward}")
        print(f"Room       : {selected_bed.room}")
        print(f"Priority   : {request.priority_score}")
        print("Bed Status : reserved")
        print(f"Request    : {request.status}")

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

            compatible_beds=self.find_compatible_beds(request)

            if not compatible_beds:
                continue

            
            print("\nSelected request from priority queue:")
            print(f"Request ID : {request.request_id}")
            print(f"Patient    : {request.patient_ref}")
            print(f"Priority   : {request.priority_score}")

            self.assign_bed_to_request(request.request_id)
            return
        print("\nNo compatible beds available for any pending requests.")