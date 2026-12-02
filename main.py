from models.bed import Bed
from services.bed_service import BedService
bed_service = BedService()
def display_menu():
    print("\n===== BED MANAGEMENT SYSTEM =====")
    print("1. Add New Bed")
    print("2. View All Beds")
    print("3. View Available Beds")
    print("4. Search Bed")
    print("5. Update Bed Information")
    print("6. Manage Bed Status")
    print("7. Filter Beds by Ward")
    print("8. Filter Beds by Status")
    print("9. Exit")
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
        elif choice == "4":
            bed_id = input("Enter Bed ID to search: ")
            bed = bed_service.search_bed(bed_id)
            if bed:
                print(bed.to_dict())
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
                    print(bed.to_dict())
            else:
                print("No beds found in this ward!")
        elif choice == "8":
            status = input("Enter Bed Status: ")
            bed_service.filter_bed_by_status(status)
        elif choice == "9":
            print("Exiting Bed Management System...")
            break
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main()


