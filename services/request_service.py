from models.bed_request import BedRequest
from storage.json_storage import load_data, save_data
from models.priority import calculate_priority
from models.priority_queue import sort_requests_by_priority


from datetime import datetime


class RequestService:

    def __init__(self):
        self.requests = []
        self.load_requests()

    def load_requests(self):

        data = load_data("bed_requests.json")

        self.requests = [
            BedRequest.from_dict(item)
            for item in data
        ]

    def save_requests(self):

        data = [
            request.to_dict()
            for request in self.requests
        ]

        save_data("bed_requests.json", data)



    def generate_request_id(self):

        if not self.requests:
            return "REQ001"

        last_request = self.requests[-1]

        number = int(
            last_request.request_id.replace("REQ", "")
        )

        return f"REQ{number + 1:03d}"

    def add_request(
        self,
        patient_ref,
        urgency,
        needs_isolation,
        requested_ward,
        gender
    ):

        request = BedRequest(
            request_id=self.generate_request_id(),
            patient_ref=patient_ref,
            urgency=urgency,
            needs_isolation=needs_isolation,
            requested_ward=requested_ward,
            gender=gender,
            priority_score=None
        )

        self.requests.append(request)

        self.save_requests()

        print("Bed request created successfully!")
        

        return request


    def update_priority_scores(self):

        self.load_requests()

        for request in self.requests:

            if request.status == "pending":

                request.priority_score = calculate_priority(request)

        self.save_requests()

        print("\nPriority scores updated successfully!")

                    
    def view_priority_queue(self):
        self.update_priority_scores()

        self.load_requests()

        queue = sort_requests_by_priority(self.requests)

        if not queue:
            print("\nNo pending requests found.")
            return

        print("\n========== PRIORITY QUEUE ==========")

        for index, request in enumerate(queue, start=1):

            print("------------------------------------")

            print(f"Position     : {index}")
            print(f"Request ID   : {request.request_id}")
            print(f"Patient      : {request.patient_ref}")
            print(f"Ward         : {request.requested_ward}")
            print(f"Urgency      : {request.urgency}")
            print(f"Priority     : {request.priority_score}")
            print(f"Requested At : {request.requested_at}")

    def view_all_requests(self):
        requests=self.load_requests()

        if not self.requests:
            print("\nNo bed requests found.")
            return

        print("\n========== BED REQUESTS ==========")

        for request in self.requests:
            print("----------------------------------")

            print(f"Request ID : {request.request_id}")
            print(f"Patient    : {request.patient_ref}")
            print(f"Ward       : {request.requested_ward}")
            print(f"Gender     : {request.gender}")
            print(f"Isolation  : {request.needs_isolation}")
            print(f"Urgency    : {request.urgency}")
            print(f"Status     : {request.status}")   