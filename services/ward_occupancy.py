class WardOccupancy:

    def __init__(self, beds):
        self.beds = beds

    def get_total_beds(self, ward):
        count = 0

        for bed in self.beds:
            if bed.ward.lower() == ward.lower():
                count += 1

        return count

    def get_occupied_count(self, ward):
        count = 0

        for bed in self.beds:
            if (
                bed.ward.lower() == ward.lower()
                and bed.status == "occupied"
            ):
                count += 1

        return count

    def get_available_count(self, ward):
        count = 0

        for bed in self.beds:
            if (
                bed.ward.lower() == ward.lower()
                and bed.status == "available"
            ):
                count += 1

        return count

    def get_reserved_count(self, ward):
        count = 0

        for bed in self.beds:
            if (
                bed.ward.lower() == ward.lower()
                and bed.status == "reserved"
            ):
                count += 1

        return count

    def get_occupancy_percentage(self, ward):
        total = self.get_total_beds(ward)

        if total == 0:
            return 0

        occupied = self.get_occupied_count(ward)

        return round((occupied / total) * 100, 2)