
from services.bed_service import BedService
from services.patient_flow import PatientFlowService, EventLog
from services.cleaning_service import CleaningManager

from models.bed import Bed
from models.adt_event import AdmitEvent, DischargeEvent, TransferEvent

bed_service = BedService()

event_log = EventLog()
patient_flow = PatientFlowService(bed_service.beds, event_log)

cleaning_manager = CleaningManager(bed_service)

#Bed Inventory Menu

def bed_inventory_menu():

    while True:
        print("\n===== BED INVENTORY =====")
        print("1. Add New Bed")
        print("2. View All Beds")
        print("3. View Available Beds")
        print("4. Search Bed")
        print("5. Update Bed Information")
        print("6. Manage Bed Status")
        print("7. Filter Beds by Ward")
        print("8. Filter Beds by Status")
        print("9. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            bed_id = input("Enter Bed ID: ")
            ward = input("Enter Ward: ")
            room = input("Enter Room: ")
            gender_rule = input("Enter Gender Rule (any/male/female): ")
            isolation_type = input(
                "Enter Isolation Type (none/contact/droplet/airborne): "
            )

            bed = Bed(
                bed_id=bed_id,
                ward=ward,
                room=room,
                gender_rule=gender_rule,
                isolation_type=isolation_type
            )

            bed_service.add_bed(bed)

        elif choice == "2":
            bed_service.view_all_beds()

        elif choice == "3":
            bed_service.view_available_beds()

        elif choice == "4":
            bed_id = input("Enter Bed ID: ")
            bed = bed_service.search_bed(bed_id)

            if bed:
                print("\nBed Found")
                print("Bed ID:", bed.bed_id)
                print("Ward:", bed.ward)
                print("Room:", bed.room)
                print("Status:", bed.status)
                print("Isolation:", bed.isolation_type)
            else:
                print("Bed not found!")

        elif choice == "5":
            bed_id = input("Enter Bed ID to update: ")
            bed_service.update_bed(bed_id)

        elif choice == "6":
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

        elif choice == "7":
            ward = input("Enter Ward: ")
            beds = bed_service.filter_bed_by_ward(ward)

            if beds:
                for bed in beds:
                    print(
                        bed.bed_id,
                        bed.ward,
                        bed.room,
                        bed.status
                    )
            else:
                print("No beds found in this ward.")

        elif choice == "8":
            status = input("Enter Status: ").lower()
            beds = bed_service.filter_bed_by_status(status)

            if beds:
                for bed in beds:
                    print(
                        bed.bed_id,
                        bed.ward,
                        bed.room,
                        bed.status
                    )
            else:
                print("No beds found with this status.")

        elif choice == "9":
            break

        else:
            print("Invalid choice!")


#patient Flow Menu

def patient_flow_menu():

    while True:
        print("\n===== PATIENT FLOW =====")
        print("1. Admit Patient")
        print("2. Discharge Patient")
        print("3. Transfer Patient")
        print("4. Check Sequence Gaps")
        print("5. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice in ("1", "2", "3"):

            print("\n--- Configure / Select Source ---")

            source_system = input("Enter Source System: ")
            source_seq = int(input("Enter Source Sequence Number: "))
            patient_ref = input("Enter Patient Reference: ")

            event = None
            discharge_bed_id = None

            if choice == "1":
                to_bed_id = input("Enter Destination Bed ID: ")

                event = AdmitEvent(
                    source_system,
                    source_seq,
                    patient_ref,
                    to_bed_id
                )

            elif choice == "2":
                from_bed_id = input("Enter Source Bed ID: ")
                discharge_bed_id = from_bed_id

                event = DischargeEvent(
                    source_system,
                    source_seq,
                    patient_ref,
                    from_bed_id
                )

            elif choice == "3":
                from_bed_id = input("Enter Source Bed ID: ")
                to_bed_id = input("Enter Destination Bed ID: ")

                event = TransferEvent(
                    source_system,
                    source_seq,
                    patient_ref,
                    from_bed_id,
                    to_bed_id
                )


            result = patient_flow.handle(event)

            print("\nEvent Result:", result)
            if discharge_bed_id is not None:

                bed = bed_service.search_bed(discharge_bed_id)

                if bed and bed.status == "cleaning":
                    cleaning_manager.create_task(discharge_bed_id)

        elif choice == "4":
            source_system = input("Enter Source System: ")
            patient_flow.check_gaps(source_system)

        elif choice == "5":
            break

        else:
            print("Invalid choice!")



#Cleaning Management Menu


def cleaning_management_menu():

    while True:
        print("\n===== CLEANING MANAGEMENT =====")
        print("1. Create Cleaning Task")
        print("2. View Cleaning Tasks")
        print("3. Complete Cleaning Task")
        print("4. Check Overdue Tasks")
        print("5. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            bed_id = input("Enter Bed ID: ")

            cleaning_manager.create_task(bed_id)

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

        elif choice == "5":
            break

        else:
            print("Invalid choice!")




#Main

def main():

    while True:
        print("\n===================================")
        print("     HOSPITAL MANAGEMENT SYSTEM")
        print("===================================")

        print("1. Bed Inventory")
        print("2. Patient Flow")
        print("3. Cleaning Management")
        print("4. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            bed_inventory_menu()

        elif choice == "2":
            patient_flow_menu()

        elif choice == "3":
            cleaning_management_menu()

        elif choice == "4":
            print("Thank you for using Hospital Management System!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
