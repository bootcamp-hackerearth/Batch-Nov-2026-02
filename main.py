import json
from pathlib import Path
from models.bed import Bed
from services.bed_service import BedService
from services.patient_flow import PatientFlowService, EventLog
from services.cleaning_service import CleaningManager
from services.request_service import RequestService
from services.assignment_service import AssignmentService
from models.adt_event import AdmitEvent, DischargeEvent, TransferEvent

from exceptions import RequestAssignmentError
from services.adt_feed_monitor import ADTFeedMonitor
from services.ward_occupancy import WardOccupancy
from services.forecast_service import WardForecasting

def load_historical_data():
    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "historical_data.json"
    )

    with open(file_path, "r") as file:
        data = json.load(file)

    if isinstance(data, dict):
        return data.get("events", [])

    return data

def read_required(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("This field is required.")


bed_service = BedService()
event_log = EventLog()
request_service = RequestService()
assignment_service = AssignmentService(
    bed_service,
    request_service
)

patient_flow = PatientFlowService(
    beds=bed_service.beds,
    log=event_log
)

cleaning_manager = CleaningManager(bed_service)

adt_monitor = ADTFeedMonitor(timeout_minutes=10)
adt_monitor.load_from_events(event_log)

occupancy = WardOccupancy(bed_service.beds)

historical_events = load_historical_data()

forecasting = WardForecasting(
    bed_service.beds,
    historical_events
)


#Bed Inventory Menu 

def add_new_bed():
    print("\n--- Add New Bed ---")

    try:
        bed_id = input("Enter Bed ID: ").strip()

        if not bed_id:
            raise ValueError("Bed ID cannot be empty!")

        if bed_service.search_bed(bed_id):
            raise ValueError("Bed ID already exists!")

        ward = input("Enter Ward: ").strip()

        if not ward:
            raise ValueError("Ward cannot be empty!")

        room = input("Enter Room: ").strip()

        if not room:
            raise ValueError("Room cannot be empty!")

        gender_rule = input(
            "Enter Gender Rule (any/male/female): "
        ).strip().lower()

        if not gender_rule:
            gender_rule = "any"

        if gender_rule not in ["any", "male", "female"]:
            raise ValueError("Invalid Gender Rule!")


        isolation_type = input(
            "Enter Isolation Type (none/contact/droplet/airborne): "
        ).strip().lower()

        if not isolation_type:
            isolation_type = "none"

        if isolation_type not in ["none", "contact", "droplet", "airborne"]:
            raise ValueError("Invalid Isolation Type!")

        bed = Bed(
            bed_id=bed_id,
            ward=ward,
            room=room,
            gender_rule=gender_rule,
            isolation_type=isolation_type
        )

        bed_service.add_bed(bed)

    except ValueError as error:
        print("Error:", error)


def search_bed():
    bed_id = input("Enter Bed ID: ")
    bed = bed_service.search_bed(bed_id)

    if bed is None:
        print("Bed not found!")
    else:
        print("\n--- Bed Details ---")
        print(f"Bed ID: {bed.bed_id}")
        print(f"Ward: {bed.ward}")
        print(f"Room: {bed.room}")
        print(f"Gender Rule: {bed.gender_rule}")
        print(f"Isolation Type: {bed.isolation_type}")
        print(f"Status: {bed.status}")
        print(f"Patient Reference: {bed.current_patient_ref}")


def filter_beds_by_ward():
    ward = input("Enter Ward Name: ")
    beds = bed_service.filter_bed_by_ward(ward)

    if not beds:
        print("No beds found in this ward.")
        return

    for bed in beds:
        print(
            f"Bed ID: {bed.bed_id}, "
            f"Room: {bed.room}, "
            f"Status: {bed.status}"
        )


def manage_bed_status():
    bed_id = input("Enter Bed ID: ")
    new_status = input("Enter New Status: ").lower()

    patient_ref = None

    if new_status == "occupied":
        patient_ref = input("Enter Patient Reference: ")

    bed_service.update_bed_status(
        bed_id,
        new_status,
        patient_ref
    )


def filter_beds_by_status():
    status = input(
        "Enter Status (available/occupied/reserved/cleaning/blocked): "
    ).lower()

    beds = bed_service.filter_bed_by_status(status)

    if not beds:
        print("No beds found with this status.")
        return

    for bed in beds:
        print(
            f"Bed ID: {bed.bed_id}, "
            f"Ward: {bed.ward}, "
            f"Room: {bed.room}, "
            f"Status: {bed.status}"
        )





def request_menu():

    while True:

        print("\n========== BED REQUEST & ASSIGNMENT ==========")

        print("1. Create Bed Request")
        print("2. View All Requests")
        print("3. Calculate Priority Score")
        print("4. View Priority Queue")
        print("5. Check Compatible Beds")
        print("6. Assign Bed to Specific Request")
        print("7. Automatically Assign Next Request")
        print("8. View Assignment History")
        print("0. Back")

        choice = input("\nEnter your choice: ")
        try:
            if choice == "1":

                patient_ref = input("Enter Patient Reference: ").strip()
                requested_ward = input("Enter Required Ward: ").strip().upper()
                gender = input("Enter Gender (male/female): ").strip().lower()

                needs_isolation = input(
                    "Enter Isolation (none/contact/droplet/airborne): "
                ).strip().lower()

                urgency = input(
                    "Enter Urgency (low/medium/high/critical): "
                ).strip().lower()

                request_service.add_request(
                    patient_ref,
                            urgency,
                            needs_isolation,
                            requested_ward,
                            gender
                )

            elif choice == "2":
                request_service.view_all_requests()

            elif choice == "3":
                request_service.update_priority_scores()

            elif choice == "4":
                request_service.view_priority_queue()

            elif choice == "5":
                request_id = input("Enter Request ID: ").strip().upper()
                assignment_service.view_compatible_beds(request_id)

            elif choice == "6":
                request_id = input("Enter Request ID: ").strip().upper()
                assignment_service.assign_bed_to_request(request_id)

            elif choice == "7":
                assignment_service.assign_next_request()

            elif choice == "8":
                assignment_service.view_assignment_history()

            elif choice == "0":
                break

            else:
                print("Invalid choice. Try again.")
        except (ValueError, RequestAssignmentError) as error:
            print(f"\nError: {error}")



            
def bed_inventory_menu():
    while True:
        print("\n========== BED INVENTORY ==========")
        print("1. Add New Bed")
        print("2. View All Beds")
        print("3. View Available Beds")
        print("4. Search Bed")
        print("5. Update Bed Information")
        print("6. Manage Bed Status")
        print("7. Filter Beds by Ward")
        print("8. Filter Beds by Status")
        print("0. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_new_bed()

        elif choice == "2":
            bed_service.view_all_beds()

        elif choice == "3":
            bed_service.view_available_beds()

        elif choice=="4":

            search_bed()

        elif choice == "5":
            bed_id = input("Enter Bed ID: ")
            bed_service.update_bed(bed_id)

        elif choice == "6":
            manage_bed_status()

        elif choice == "7":
            filter_beds_by_ward()

        elif choice == "8":
            filter_beds_by_status()

        elif choice == "0":
            break

        else:
            print("Invalid choice!")


#Patient Menu

def receive_adt_event():
    print("\n--- Configure / Select Source ---")
    source_system = read_required("Enter Source System: ")

    if source_system not in patient_flow.last_applied:
        start_seq = int(input("Enter Starting Sequence Number: "))
        patient_flow.set_start(source_system, start_seq)

    else:
        print("Existing source selected.")

    print("\nSelect Event Type")
    print("1. Admit")
    print("2. Discharge")
    print("3. Transfer")

    choice = input("Enter choice: ")

    if choice not in ("1", "2", "3"):
        print("Invalid event type!")
        return

    last_applied = patient_flow.last_applied.get(source_system)

    if last_applied is not None:
        print("Last Applied Sequence:", last_applied)
        print("Next Expected Sequence:", last_applied + 1)

    source_seq = int(input("Enter Source Sequence Number: ").strip())

    patient_ref = read_required("Enter Patient Reference: ")

    if choice == "1":
        to_bed_id = read_required("Enter Destination Bed ID: ")

        if bed_service.search_bed(to_bed_id) is None:
            print("Destination bed not found!")
            return

        event = AdmitEvent(
            source_system,
            source_seq,
            patient_ref,
            to_bed_id
        )

    elif choice == "2":
        from_bed_id = read_required("Enter Current Bed ID: ")

        if bed_service.search_bed(from_bed_id) is None:
            print("Current bed not found!")
            return

        event = DischargeEvent(
            source_system,
            source_seq,
            patient_ref,
            from_bed_id
        )

    else:
        from_bed_id = read_required("Enter Current Bed ID: ")
        to_bed_id = read_required("Enter Destination Bed ID: ")

        if bed_service.search_bed(from_bed_id) is None:
            print("Source bed not found!")
            return

        if bed_service.search_bed(to_bed_id) is None:
            print("Destination bed not found!")
            return

        event = TransferEvent(
            source_system,
            source_seq,
            patient_ref,
            from_bed_id,
            to_bed_id
        )

    if choice in ("1", "3"):
        allowed = adt_monitor.check_assignment_allowed(source_system)

        if not allowed:
            return

    result = patient_flow.handle(event)

    if not result.startswith("ignored"):
        adt_monitor.record_event(event)

    bed_service.save_beds()

    if event.anomaly:
        print("\nEvent Result: processed with anomaly")
        print("Anomaly:", event.anomaly)
    else:
        print("\nEvent Result:", result)

    if (
        choice in ("2", "3")
        and event.applied
        and not event.anomaly
    ):
        cleaned_bed = bed_service.search_bed(event.from_bed_id)

        if cleaned_bed and cleaned_bed.status == "cleaning":
            print("\nCreating Cleaning Task...")
            cleaning_manager.create_task(cleaned_bed.bed_id)


def view_event_history():
    if len(event_log) == 0:
        print("No events available.")
        return

    print("\n--- ADT Event History ---")

    for event in event_log:
        print(
            f"Source: {event.source_system}, "
            f"Sequence: {event.source_seq}, "
            f"Type: {event.event_type}, "
            f"Patient: {event.patient_ref}, "
            f"Applied: {event.applied}, "
            f"Anomaly: {event.anomaly}"
        )


def view_patient_history():
    patient_ref = input("Enter Patient Reference: ").strip()
    found = False

    print("\n--- Patient Event History ---")
    print("Patient:", patient_ref)

    for event in event_log:
        if event.patient_ref == patient_ref:
            found = True

            print("\nSequence:", event.source_seq)
            print("Event:", event.event_type)
            print("Source System:", event.source_system)

            if event.event_type == "admit":
                print("To Bed:", event.to_bed_id)

            elif event.event_type == "discharge":
                print("From Bed:", event.from_bed_id)

            elif event.event_type == "transfer":
                print("From Bed:", event.from_bed_id)
                print("To Bed:", event.to_bed_id)

            if event.applied:
                print("Status: Applied")
            else:
                print("Status: Held")

            print("Anomaly:", event.anomaly)

    if not found:
        print("No history found for this patient.")


def check_feed_status():
    source_system = input("Enter Source System: ").strip()

    if source_system not in patient_flow.last_applied:
        print("Source system is not configured!")
        return

    missing = patient_flow.check_gaps(source_system)

    print("\n--- Feed Status ---")
    print("Feed State:", patient_flow.feed_state[source_system])
    print("Last Applied Sequence:", patient_flow.last_applied[source_system])

    if missing:
        print("Missing Sequences:", missing)
        print("Resend Requests:", patient_flow.resend_requests)

    else:
        print("No sequence gaps found.")


def patient_flow_menu():
    while True:
        print("\n========== PATIENT FLOW ==========")
        print("1. Receive ADT Event")
        print("2. View ADT Event History")
        print("3. View Patient History")
        print("4. Check Feed Status")
        print("5. Check ADT Feed Health")
        print("6. View ADT Feed Details")
        print("0. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            receive_adt_event()

        elif choice == "2":
            view_event_history()

        elif choice == "3":
            view_patient_history()

        elif choice == "4":
            check_feed_status()

        elif choice == "5":
            adt_monitor.check_feed_health()

        elif choice == "6":
            adt_monitor.view_feed_details()

        elif choice == "0":
            break

        else:
            print("Invalid choice!")

#Cleaning Menu

def create_cleaning_task():
    print("\n--- Create Cleaning Task ---")

    bed_id = input("Enter Bed ID: ").strip()

    cleaning_manager.create_task(bed_id)


def cleaning_management_menu():
    while True:
        print("\n========== CLEANING MANAGEMENT ==========")
        print("1. Create Cleaning Task")
        print("2. View Cleaning Tasks")
        print("3. Complete Cleaning Task")
        print("4. Check Overdue Tasks")
        print("0. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            create_cleaning_task()

        elif choice == "2":
            cleaning_manager.view_tasks()

        elif choice == "3":
            try:
                task_id = int(input("Enter Cleaning Task ID: "))
                cleaning_manager.complete_task(task_id)

            except ValueError:
                print("Please enter a valid task ID.")

        elif choice == "4":
            cleaning_manager.check_overdue()

        elif choice == "0":
            break

        else:
            print("Invalid choice!")

def ward_occupancy_menu():
    ward = input("Enter Ward Name: ").strip()

    total = occupancy.get_total_beds(ward)

    if total == 0:
        print("Ward not found.")
        return

    print("\n===== WARD OCCUPANCY =====")
    print("Total Beds:", total)
    print("Occupied Beds:", occupancy.get_occupied_count(ward))
    print("Available Beds:", occupancy.get_available_count(ward))
    print("Reserved Beds:", occupancy.get_reserved_count(ward))

    print(
        "Occupancy Percentage:",
        occupancy.get_occupancy_percentage(ward),
        "%"
    )


def ward_forecasting_menu():
    ward = input("Enter Ward Name: ").strip()

    total = occupancy.get_total_beds(ward)

    if total == 0:
        print("Ward not found.")
        return

    forecast_24 = forecasting.forecast_24_hours(ward)
    forecast_72 = forecasting.forecast_72_hours(ward)

    additional_24 = forecasting.get_additional_beds_needed(ward, 24)
    additional_72 = forecasting.get_additional_beds_needed(ward, 72)

    print("\n===== WARD FORECASTING =====")
    print("Current Occupied Beds:", occupancy.get_occupied_count(ward))
    print("24-Hour Forecast:", forecast_24, "occupied beds")
    print("72-Hour Forecast:", forecast_72, "occupied beds")

    print("\n===== ADDITIONAL BED REQUIREMENT =====")
    print("Total Bed Capacity:", total, "beds")
    print("24-Hour Additional Beds Needed:", additional_24, "beds")
    print("72-Hour Additional Beds Needed:", additional_72, "beds")

#Main 

def main():
    while True:
        print("\n========== HOSPITAL MANAGEMENT SYSTEM ==========")
        print("1. Bed Inventory Management")
        print("2. Patient Flow Management")
        print("3. Cleaning Management")
        print("4. Bed Request & Assignment Management")
        print("5. Ward Occupancy")
        print("6. Ward Forecasting")
        print("0. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            bed_inventory_menu()

        elif choice == "2":
            patient_flow_menu()

        elif choice == "3":
            cleaning_management_menu()

        elif choice == "4":
            request_menu()

        elif choice == "5":
            ward_occupancy_menu()

        elif choice == "6":
            ward_forecasting_menu()

        elif choice == "0":
            print("Exiting Hospital Management System...")
            break

        else:
            print("Invalid choice!")


# if __name__ == "__main__":
#     main()