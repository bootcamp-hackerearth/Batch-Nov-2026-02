
from models.bed import Bed
from services.bed_service import BedService

from services.patient_flow import PatientFlowService, EventLog
from models.adt_event import AdmitEvent, DischargeEvent, TransferEvent


# Initialize services
bed_service = BedService()
event_log = EventLog()

patient_flow = PatientFlowService(
    beds=bed_service.beds,
    log=event_log
)

configured_sources = set()


# ==========================================
# BED INVENTORY
# ==========================================

def add_new_bed():
    print("\n--- Add New Bed ---")

    bed_id = input("Enter Bed ID: ")
    ward = input("Enter Ward: ")
    room = input("Enter Room: ")
    gender_rule = input("Enter Gender Rule (any/male/female): ").lower()
    isolation_type = input(
        "Enter Isolation Type (none/contact/droplet/airborne): "
    ).lower()

    bed = Bed(
        bed_id=bed_id,
        ward=ward,
        room=room,
        gender_rule=gender_rule,
        isolation_type=isolation_type
    )

    bed_service.add_bed(bed)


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
    )

    bed_service.filter_bed_by_status(status)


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

        elif choice == "4":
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


# ==========================================
# PATIENT FLOW
# ==========================================

def configure_source():

    source_system = input("Enter Source System: ")

    if source_system in configured_sources:
        print("Source already configured!")
        return source_system

    start_seq = int(input("Enter Starting Sequence Number: "))

    patient_flow.set_start(source_system, start_seq)

    configured_sources.add(source_system)

    print("Source configured successfully!")

    return source_system


def receive_adt_event():

    print("\n--- Configure / Select Source ---")

    source_system = input("Enter Source System: ")

    if source_system not in configured_sources:

        start_seq = int(input("Enter Starting Sequence Number: "))

        patient_flow.set_start(source_system, start_seq)
        configured_sources.add(source_system)

    print("\nSelect Event Type")
    print("1. Admit")
    print("2. Discharge")
    print("3. Transfer")

    choice = input("Enter choice: ")

    source_seq = int(input("Enter Source Sequence Number: "))
    patient_ref = input("Enter Patient Reference: ")

    if choice == "1":

        to_bed_id = input("Enter Destination Bed ID: ")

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

        from_bed_id = input("Enter Current Bed ID: ")

        if bed_service.search_bed(from_bed_id) is None:
            print("Current bed not found!")
            return

        event = DischargeEvent(
            source_system,
            source_seq,
            patient_ref,
            from_bed_id
        )

    elif choice == "3":

        from_bed_id = input("Enter Current Bed ID: ")
        to_bed_id = input("Enter Destination Bed ID: ")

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

    else:
        print("Invalid event type!")
        return

    result = patient_flow.handle(event)

    # Save updated bed information
    bed_service.save_beds()

    print("\nEvent Result:", result)

    if event.anomaly:
        print("Anomaly:", event.anomaly)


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

    patient_ref = input("Enter Patient Reference: ")

    found = False

    print("\n--- Patient Event History ---")

    for event in event_log:

        if event.patient_ref == patient_ref:

            found = True

            print(
                f"Sequence: {event.source_seq}, "
                f"Event: {event.event_type}, "
                f"Applied: {event.applied}, "
                f"Anomaly: {event.anomaly}"
            )

    if not found:
        print("No history found for this patient.")


def check_feed_status():

    source_system = input("Enter Source System: ")

    if source_system not in configured_sources:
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

        elif choice == "0":
            break

        else:
            print("Invalid choice!")


# ==========================================
# MAIN MENU
# ==========================================

def main():

    while True:

        print("\n========== HOSPITAL MANAGEMENT SYSTEM ==========")
        print("1. Bed Inventory Management")
        print("2. Patient Flow Management")
        print("0. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            bed_inventory_menu()

        elif choice == "2":
            patient_flow_menu()

        elif choice == "0":
            print("Exiting Hospital Management System...")
            break

        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()
