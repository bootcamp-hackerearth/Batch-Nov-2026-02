
from app.models.bed import Bed


class WardOccupancy:

    VALID_STATUSES = [
        "occupied",
        "available",
        "reserved",
        "cleaning",
        "blocked"
    ]

    def get_total_beds(self, ward):
        return Bed.query.filter(
            Bed.ward.ilike(ward)
        ).count()

    def get_status_count(self, ward, status):
        return Bed.query.filter(
            Bed.ward.ilike(ward),
            Bed.status == status
        ).count()

    def get_occupied_count(self, ward):
        return self.get_status_count(ward, "occupied")

    def get_available_count(self, ward):
        return self.get_status_count(ward, "available")

    def get_reserved_count(self, ward):
        return self.get_status_count(ward, "reserved")

    def get_cleaning_count(self, ward):
        return self.get_status_count(ward, "cleaning")

    def get_blocked_count(self, ward):
        return self.get_status_count(ward, "blocked")

    def get_occupancy_percentage(self, ward):
        total = self.get_total_beds(ward)

        if total == 0:
            return 0

        occupied = self.get_occupied_count(ward)

        return round((occupied / total) * 100, 2)

    def get_ward_summary(self, ward):

        total = self.get_total_beds(ward)

        if total == 0:
            raise ValueError("Ward not found or has no beds!")

        return {
            "ward": ward,
            "total_beds": total,
            "occupied": self.get_occupied_count(ward),
            "available": self.get_available_count(ward),
            "reserved": self.get_reserved_count(ward),
            "cleaning": self.get_cleaning_count(ward),
            "blocked": self.get_blocked_count(ward),
            "occupancy_percentage": self.get_occupancy_percentage(ward)
        }

    def get_all_wards_summary(self):

        wards = Bed.query.with_entities(
            Bed.ward
        ).distinct().all()

        return [
            self.get_ward_summary(ward[0])
            for ward in wards
        ]
