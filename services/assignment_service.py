from storage.json_storage import load_data,save_data
from datetime import datetime
from models.compatibility import is_bed_compatible
from models.priority_queue import sort_requests_by_priority

from models.priority import calculate_priority


def find_compatible_beds(request):

    beds = load_data("beds.json")

    compatible_beds = []

    for bed in beds:

        if is_bed_compatible(bed, request):

            compatible_beds.append(bed)

    return compatible_beds




def view_compatible_beds(request_id):

    requests = load_data("bed_requests.json")

    request = next(
        (
            item for item in requests
            if item["request_id"] == request_id
        ),
        None
    )

    if request is None:

        print("\nRequest not found.")
        return

    if request["status"] != "pending":

        print("\nOnly pending requests can be checked.")
        return

    compatible_beds = find_compatible_beds(request)

    if not compatible_beds:

        print("\nNo compatible beds available.")
        return

    print("\n========== COMPATIBLE BEDS ==========")

    for bed in compatible_beds:

        print("------------------------------------")

        print(f"Bed ID      : {bed['bed_id']}")
        print(f"Ward        : {bed['ward']}")
        print(f"Room        : {bed['room']}")
        print(f"Gender Rule : {bed['gender_rule']}")
        print(f"Isolation   : {bed['isolation_type']}")



def assign_bed_to_request(request_id):

    requests=load_data("bed_requests.json")
    beds=load_data("beds.json")
    request=next((
        item for item in requests
        if item["request_id"]==request_id
    ),None)

    if request is None:
        print("\nRequest not found.")
        return
    if request["status"] != "pending":

        print("\nRequest is not pending.")
        return

    request["priority_score"]=calculate_priority(request)


    compatible_beds=[]

    for bed in beds:
        if is_bed_compatible(bed,request):
            compatible_beds.append(bed)

    if not compatible_beds:

        print("\nNo compatible beds available.")

        return 

    compatible_beds.sort(
        key=lambda bed:bed["bed_id"]
    )
    selected_bed=compatible_beds[0]

    selected_bed["status"] = "reserved"

    selected_bed["status_since"] = datetime.now().isoformat(
        timespec="seconds"
    )
    request["status"] = "assigned"

    request["assigned_bed_id"] = selected_bed["bed_id"]

    save_data("beds.json", beds)

    save_data("bed_requests.json", requests)


    print("\n========== BED ASSIGNMENT SUCCESSFUL ==========")

    print(f"Request ID : {request['request_id']}")

    print(f"Patient    : {request['patient_ref']}")

    print(f"Bed ID     : {selected_bed['bed_id']}")

    print(f"Ward       : {selected_bed['ward']}")

    print(f"Room       : {selected_bed['room']}")

    print(f"Priority   : {request['priority_score']}")

    print(f"Bed Status : {selected_bed['status']}")

    print(f"Request    : {request['status']}")


def assign_next_request():

    requests = load_data("bed_requests.json")

    

    for request in requests:

        if request["status"] == "pending":

            request["priority_score"] = calculate_priority(request)

    save_data("bed_requests.json", requests)

    

    queue = sort_requests_by_priority(requests)

    if not queue:

        print("\nNo pending requests available.")
        return

   

    highest_priority_request = queue[0]

    request_id = highest_priority_request["request_id"]

    print("\nSelected request from priority queue:")

    print(f"Request ID : {request_id}")

    print(f"Patient    : {highest_priority_request['patient_ref']}")

    print(f"Priority   : {highest_priority_request['priority_score']}")

    

    assign_bed_to_request(request_id)