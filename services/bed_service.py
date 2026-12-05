from datetime import datetime
from models.bed import Bed
import json
from pathlib import Path
class BedService:

    def __init__(self):
        self.beds = []
        self.file_path = Path(__file__).resolve().parent.parent / "data" / "beds.json"
        self.load_beds()

    def load_beds(self):
        if not self.file_path.exists():
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self.file_path.write_text("[]", encoding="utf-8")
        with open(self.file_path, "r") as file:
            data = json.load(file)
        self.beds = [Bed.from_dict(item) for item in data]
    
    def save_beds(self):
        data = [bed.to_dict() for bed in self.beds]
        with open(self.file_path, "w") as file:
            json.dump(data, file, indent=4)

    def add_bed(self, bed):
        for existing_bed in self.beds:
            if existing_bed.bed_id == bed.bed_id:
                print("Bed ID already exists!")
                return

        self.beds.append(bed)
        self.save_beds() 
        print("Bed added successfully!")

    def view_all_beds(self):
        if not self.beds:
            print("No beds available.")
            return
        for bed in self.beds:
            print(f"Bed ID: {bed.bed_id}, Ward: {bed.ward}, Room: {bed.room}, Gender Rule:{bed.gender_rule} Status: {bed.status} Current Patient Ref: {bed.current_patient_ref} Isolation Type: {bed.isolation_type} Status Since: {bed.status_since}")
    
    def search_bed(self, bed_id):
        for bed in self.beds:
            if bed.bed_id == bed_id:
                return bed
        return None

    
        
    
    def update_bed_status(self, bed_id, new_status, patient_ref=None):

        valid_statuses = [
            "available", "occupied", "reserved", "cleaning", "blocked"
        ]

        if new_status not in valid_statuses:
            print("Invalid bed status!")
            return False

        bed = self.search_bed(bed_id)

        if bed is None:
            print("Bed not found!")
            return False

        old_status = bed.status

        allowed_transitions = {
            "available": ["reserved", "occupied", "blocked"],
            "reserved": ["occupied", "available", "blocked"],
            "occupied": ["cleaning"],
            "cleaning": ["available", "blocked"],
            "blocked": ["available"]
        }

        if new_status not in allowed_transitions.get(old_status, []):
            print(f"Cannot change status from {old_status} to {new_status}")
            return False

        if new_status in ("reserved", "occupied") and not patient_ref:
            print("Patient reference is required!")
            return False

        bed.status = new_status

        if new_status in ("reserved", "occupied"):
            bed.current_patient_ref = patient_ref
        else:
            bed.current_patient_ref = None

        bed.status_since = datetime.now().isoformat()

        self.save_beds()

        print(f"Bed {bed_id} status updated successfully!")
        print(f"Old Status: {old_status}")
        print(f"New Status: {new_status}")
        print(f"Current Patient Ref: {bed.current_patient_ref}")

        return True


    
    def filter_bed_by_ward(self,ward):
        filtered_beds=[bed for bed in self.beds if bed.ward.lower()==ward.lower()]
        return filtered_beds
    
    def update_bed(self, bed_id):
        bed = self.search_bed(bed_id)

        if bed is None:
            print("Bed not found!")
            return

        print("\n--- Current Bed Information ---")
        print(f"Bed ID: {bed.bed_id}")
        print(f"Ward: {bed.ward}")
        print(f"Room: {bed.room}")
        print(f"Gender Rule: {bed.gender_rule}")
        print(f"Isolation Type: {bed.isolation_type}")

        print("\nEnter new details (press Enter to keep existing value)")

        new_ward = input("Enter Ward: ")
        new_room = input("Enter Room: ")
        new_gender = input("Enter Gender Rule (any/male/female): ")
        new_isolation = input("Enter Isolation Type (none/contact/droplet/airborne): ")

        if new_ward:
          bed.ward = new_ward

        if new_room:
          bed.room = new_room

        if new_gender:
         if new_gender.lower() in ["any", "male", "female"]:
                bed.gender_rule = new_gender.lower()
         else:
            print("Invalid gender rule. Keeping old value.")

        if new_isolation:
             if new_isolation.lower() in ["none", "contact", "droplet", "airborne"]:
                 bed.isolation_type = new_isolation.lower()
             else:
                  print("Invalid isolation type. Keeping old value.")

        self.save_beds()

        print("\nBed information updated successfully!")
            
    def view_available_beds(self):
        available_beds = []

        for bed in self.beds:
            if bed.status == "available":
                available_beds.append(bed)

        if not available_beds:
          print("No available beds found.")
          return

        print("\n--- Available Beds ---")

        for bed in available_beds:
          print(f"Bed ID: {bed.bed_id}")
          print(f"Ward: {bed.ward}")
          print(f"Room: {bed.room}")
          print(f"Gender Rule: {bed.gender_rule}")
          print(f"Isolation Type: {bed.isolation_type}")
          print(f"Status: {bed.status}")
          print("----------------------")
        
          
    def filter_bed_by_status(self, status):      
        valid_statuses = [
            "available",
            "occupied",
            "reserved",
            "cleaning",
            "blocked"
        ]
        status = status.lower()
        if status not in valid_statuses:
            print("Invalid bed status!")
            return
        filtered_beds = [
            bed for bed in self.beds
            if bed.status.lower() == status
        ]
        if not filtered_beds:
            print(f"No beds found with status: {status}")
            return
        print(f"\n--- Beds with status: {status} ---")

        for bed in filtered_beds:
            print(
                f"Bed ID: {bed.bed_id}, "
                f"Ward: {bed.ward}, "
                f"Room: {bed.room}, "
                f"Status: {bed.status}"
            )