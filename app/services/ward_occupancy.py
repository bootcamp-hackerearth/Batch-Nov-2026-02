from app.models import Bed

class WardOccupancyService:

    @staticmethod
    def get_ward_occupancy(ward):

        beds = Bed.query.filter(
            Bed.ward.ilike(ward)
        ).all()

        if not beds:
            raise ValueError(f"Ward '{ward}' not found.")

        total = len(beds)

        occupied = 0
        available = 0
        reserved = 0

        for bed in beds:

            if bed.status == "occupied":
                occupied += 1

            elif bed.status == "available":
                available += 1

            elif bed.status == "reserved":
                reserved += 1

        if total == 0:
            occupancy_percentage = 0
        else:
            occupancy_percentage = round((occupied / total) * 100, 2)

        return {
            "ward": ward,
            "total_beds": total,
            "occupied": occupied,
            "available": available,
            "reserved": reserved,
            "occupancy_percentage": occupancy_percentage
        }
