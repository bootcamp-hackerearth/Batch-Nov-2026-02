
import math
from datetime import datetime, timedelta, timezone

from app.models.adt_event import AdtEvent
from app.models.bed import Bed
from app.services.ward_occupancy import WardOccupancy


class WardForecasting:

    def __init__(self):
        self.occupancy = WardOccupancy()

    def parse_event_time(self, event_time):
        parsed_time = datetime.fromisoformat(
            event_time.replace("Z", "+00:00")
        )

        if parsed_time.tzinfo is None:
            parsed_time = parsed_time.replace(
                tzinfo=timezone.utc
            )

        return parsed_time.astimezone(timezone.utc)

    def get_historical_event_changes(self, ward):

        events = AdtEvent.query.filter_by(
            applied=True
        ).all()

        beds = {
            bed.bed_id: bed.ward
            for bed in Bed.query.all()
        }

        changes = {}

        for event in events:

            try:
                event_time = self.parse_event_time(
                    event.event_time
                )
            except (ValueError, TypeError, AttributeError):
                continue

            key = (event_time.date(), event_time.hour)

            if event.event_type == "admit":

                bed_ward = beds.get(event.to_bed_id)

                if bed_ward and bed_ward.lower() == ward.lower():
                    changes[key] = changes.get(key, 0) + 1

            elif event.event_type == "discharge":

                bed_ward = beds.get(event.from_bed_id)

                if bed_ward and bed_ward.lower() == ward.lower():
                    changes[key] = changes.get(key, 0) - 1

            elif event.event_type == "transfer":

                from_ward = beds.get(event.from_bed_id)
                to_ward = beds.get(event.to_bed_id)

                if from_ward and from_ward.lower() == ward.lower():
                    changes[key] = changes.get(key, 0) - 1

                if to_ward and to_ward.lower() == ward.lower():
                    changes[key] = changes.get(key, 0) + 1

        return changes

    def get_average_net_change(
        self,
        historical_changes,
        future_time
    ):

        observed_changes = []

        for week in range(1, 5):

            previous_date = (
                future_time - timedelta(days=7 * week)
            ).date()

            key = (previous_date, future_time.hour)

            if key in historical_changes:
                observed_changes.append(
                    historical_changes[key]
                )

        if not observed_changes:
            return 0, 0

        average = sum(observed_changes) / len(observed_changes)

        return average, len(observed_changes)

    def forecast_occupancy(self, ward, hours):

        reference_time = datetime.now(timezone.utc)

        current_occupied = (
            self.occupancy.get_occupied_count(ward)
        )

        historical_changes = (
            self.get_historical_event_changes(ward)
        )

        predicted_change = 0
        total_observations = 0
        hours_without_history = 0

        for hour in range(1, hours + 1):

            future_time = (
                reference_time + timedelta(hours=hour)
            )

            average, observations = (
                self.get_average_net_change(
                    historical_changes,
                    future_time
                )
            )

            predicted_change += average
            total_observations += observations

            if observations == 0:
                hours_without_history += 1

        forecast = math.ceil(
            max(0, current_occupied + predicted_change)
        )

        total_beds = self.occupancy.get_total_beds(ward)

        additional_beds = max(
            0,
            forecast - total_beds
        )

        return {
            "ward": ward,
            "forecast_hours": hours,
            "current_occupied": current_occupied,
            "forecast_occupied": forecast,
            "total_beds": total_beds,
            "additional_beds_needed": additional_beds,
            "historical_observations": total_observations,
            "hours_without_history": hours_without_history,
            "insufficient_history": total_observations == 0
        }

    def forecast_24_hours(self, ward):
        return self.forecast_occupancy(ward, 24)

    def forecast_72_hours(self, ward):
        return self.forecast_occupancy(ward, 72)
