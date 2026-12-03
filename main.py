from dbm import error

from models.bed import Bed
from services.bed_service import BedService
from services.request_service import RequestService
from services.bed_service import BedService
from services.request_service import RequestService
from services.assignment_service import AssignmentService


bed_service = BedService()
def display_menu():
    print("\n===== BED MANAGEMENT SYSTEM =====")
    print("1. Add New Bed")
    print("2. View All Beds")
    print("3. View Available Beds")
    print("4. Create Bed Request")
    print("5. Search Bed")
    print("6. Update Bed Information")
    print("7. Manage Bed Status")
    print("8. Exit")


def request_menu():


    
    request_service = RequestService()
    assignment_service = AssignmentService(
        bed_service,
        request_service
    )

    while True:

        print("\n========== BED REQUEST MENU ==========")

        print("1. Create Bed Request")
        print("2. View All Requests")
        print("3. Calculate Priority Score")
        print("4, view the priority queue")
        print("5. Check Compatible Beds")
        print("6. Assign Bed to Specific Request")

        print("7. Automatically Assign Next Request")
        print("0. Back")

        choice = input("\nEnter your choice: ")

        if choice == "1":

            patient_ref = input("Enter Patient Reference: ").strip()

            ward = input("Enter Required Ward: ").strip().upper()

            gender = input("Enter Gender (male/female): ").strip().lower()

            isolation = input(
                "Enter Isolation (none/contact/droplet/airborne): "
            ).strip().lower()

            urgency = input(
                "Enter Urgency (low/medium/high/critical): "
            ).strip().lower()

            try:
                request_service.add_request(
                patient_ref=patient_ref,
                urgency=urgency,
                needs_isolation=isolation,
                requested_ward=ward,
                gender=gender
    )

            except ValueError as error:
                print(f"Error: {error}")


        elif choice == "2":

            request_service.view_all_requests()

        elif choice=="3":
            request_service.update_priority_scores()


        elif choice=="4":
            request_service.view_priority_queue()

        elif choice=="5":
            request_id=input("enter request id:").strip().upper()

            assignment_service.view_compatible_beds(request_id)

        elif choice == "6":

            request_id = input("Enter Request ID: ").strip().upper()

            assignment_service.assign_bed_to_request(request_id)

        elif choice == "7":

            assignment_service.assign_next_request()

        elif choice == "0":

            break

        else:

            print("Invalid choice. Try again.")


def main():
    while True:
        display_menu()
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
                bed_id,
                ward,
                room,
                gender_rule,
                isolation_type
            )
            bed_service.add_bed(bed)
        elif choice == "2":
            bed_service.view_all_beds()
        elif choice == "3":
            bed_service.view_available_beds()
        elif choice=="4":
            request_menu()
        elif choice == "5":
            bed_id = input("Enter Bed ID to search: ")
            bed = bed_service.search_bed(bed_id)
            if bed:
                print(bed.to_dict())
            else:
                print("Bed not found!")
        elif choice == "6":
            bed_id = input("Enter Bed ID to update: ")
            bed_service.update_bed(bed_id)
        elif choice == "7":
            bed_id = input("Enter Bed ID: ")
            new_status = input("Enter New Status: ").lower()
            bed_service.update_bed_status(bed_id, new_status)
        elif choice == "8":
            print("Exiting Bed Management System...")
            break
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main()


