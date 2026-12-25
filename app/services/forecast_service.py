from datetime import datetime, timedelta, timezone
import math

from app.models import AdtEvent, Bed
from app.services.ward_occupancy import WardOccupancyService

class WardForecastingService:

    def get_historical_net_change(self, ward, reference_time):

        if reference_time.tzinfo is None:
            reference_time = reference_time.replace(tzinfo=timezone.utc)

        start_time = reference_time - timedelta(days=7)

        events = AdtEvent.query.filter_by(
            processing_status="applied"
        ).all()

        beds = {
            bed.bed_id: bed.ward
            for bed in Bed.query.all()
        }

        net_change = {}

        for event in events:

            event_time = event.received_at

            if event_time.tzinfo is None:
                event_time = event_time.replace(tzinfo=timezone.utc)

            if not (start_time <= event_time < reference_time):
                continue

            key = (
                event_time.weekday(),
                event_time.hour
            )

            if event.event_type == "admit":

                event_ward = beds.get(event.to_bed_id)

                if event_ward and event_ward.lower() == ward.lower():
                    net_change[key] = net_change.get(key, 0) + 1

            elif event.event_type == "discharge":

                event_ward = beds.get(event.from_bed_id)

                if event_ward and event_ward.lower() == ward.lower():
                    net_change[key] = net_change.get(key, 0) - 1

            elif event.event_type == "transfer":

                from_ward = beds.get(event.from_bed_id)
                to_ward = beds.get(event.to_bed_id)

                if from_ward and from_ward.lower() == ward.lower():
                    net_change[key] = net_change.get(key, 0) - 1

                if to_ward and to_ward.lower() == ward.lower():
                    net_change[key] = net_change.get(key, 0) + 1

        return net_change


    def forecast_occupancy(self, ward, hours):

        reference_time = datetime.now(timezone.utc)

        current_data = WardOccupancyService.get_ward_occupancy(ward)

        current_occupied = current_data["occupied"]

        historical_net = self.get_historical_net_change(
            ward,
            reference_time
        )

        predicted_change = 0

        for hour in range(1, hours + 1):

            future_time = reference_time + timedelta(hours=hour)

            key = (
                future_time.weekday(),
                future_time.hour
            )

            predicted_change += historical_net.get(key, 0)

        forecast = current_occupied + predicted_change

        if forecast < 0:
            forecast = 0

        return math.ceil(forecast)

    def get_additional_beds_needed(self, ward, hours):

        forecast = self.forecast_occupancy(ward, hours)

        total_beds = WardOccupancyService.get_ward_occupancy(ward)["total_beds"]

        if forecast > total_beds:
            return forecast - total_beds

        return 0

    def forecast_24_hours(self, ward):
        return self.forecast_occupancy(ward, 24)

    def forecast_72_hours(self, ward):
        return self.forecast_occupancy(ward, 72)
