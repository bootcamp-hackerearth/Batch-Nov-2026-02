import math
from datetime import datetime, timedelta
from app.services.ward_occupancy import WardOccupancy

class WardForecasting:

    def __init__(self, beds, events):
        self.beds = beds
        self.events = events
        self.occupancy = WardOccupancy(beds)

    def get_historical_net_change(self, ward, reference_time):
        start_time = reference_time - timedelta(days=7)
        net_change = {}

        for event in self.events:
            event_time = datetime.fromisoformat(
                event["occurred_at"]
            )

            if event["ward"].lower() != ward.lower():
                continue

            if start_time <= event_time < reference_time:
                key = (
                    event_time.weekday(),
                    event_time.hour
                )

                if key not in net_change:
                    net_change[key] = 0

                if event["event_type"] == "admit":
                    net_change[key] += 1

                elif event["event_type"] == "discharge":
                    net_change[key] -= 1

        return net_change

    def forecast_occupancy(self, ward, hours):
        reference_time = datetime.now()

        current_occupied = (
            self.occupancy.get_occupied_count(ward)
        )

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

        total_beds = self.occupancy.get_total_beds(ward)

        if forecast > total_beds:
            return forecast - total_beds

        return 0

    def forecast_24_hours(self, ward):
        return self.forecast_occupancy(ward, 24)

    def forecast_72_hours(self, ward):
        return self.forecast_occupancy(ward, 72)