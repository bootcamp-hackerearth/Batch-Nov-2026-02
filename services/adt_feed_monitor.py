from datetime import datetime, timedelta

class ADTFeedMonitor:

    def __init__(self, timeout_minutes=10):
        self.feed_data = {}
        self.timeout_minutes = timeout_minutes

    def record_event(self, event):
        source = event.source_system
        received_at = event.received_at or datetime.now()

        if source not in self.feed_data:
            self.feed_data[source] = {
                "last_received_at": None,
                "last_received_sequence": None,
                "total_events_received": 0
            }

        feed = self.feed_data[source]

        feed["last_received_at"] = received_at
        feed["last_received_sequence"] = event.source_seq
        feed["total_events_received"] += 1

    def get_feed_status(self, source):

        if source not in self.feed_data:
            return "UNKNOWN"

        feed = self.feed_data[source]

        if feed["last_received_at"] is None:
            return "UNKNOWN"

        time_difference = (
            datetime.now() - feed["last_received_at"]
        )

        if time_difference > timedelta(minutes=self.timeout_minutes):
            return "STALE"

        return "HEALTHY"

    def check_assignment_allowed(self, source):

        status = self.get_feed_status(source)

        if status == "STALE":

            print("\nWARNING: ADT FEED IS STALE!")
            print("No recent ADT events have been received.")
            print("Last received:", self.feed_data[source]["last_received_at"])

            confirmation = input(
                "\nDo you want to continue with bed assignment? (yes/no): "
            ).strip().lower()

            if confirmation == "yes":
                print("Stale feed override confirmed.")
                return True

            print("Bed assignment cancelled.")
            return False

        if status == "UNKNOWN":
            print("\nWarning: ADT feed status is unknown.")
            print("No events have been received from this source yet.")

        else:
            print("\nADT feed is healthy.")

        return True

    def check_feed_health(self):

        if not self.feed_data:
            print("No ADT events received yet.")
            return

        for source in self.feed_data:

            status = self.get_feed_status(source)

            print("\nSource System:", source)
            print("Feed Status:", status)

            if status == "HEALTHY":
                print("ADT feed is working normally.")

            elif status == "STALE":
                print("WARNING: No recent ADT events received!")
                print(
                    "Last received:",
                    self.feed_data[source]["last_received_at"]
                )

            else:
                print("ADT feed status is unknown.")

    def view_feed_details(self):

        if not self.feed_data:
            print("No feed information available.")
            return

        for source, feed in self.feed_data.items():

            print("\nSource System:", source)
            print("Last Received:", feed["last_received_at"])
            print(
                "Last Received Sequence:",
                feed["last_received_sequence"]
            )
            print(
                "Total Events Received:",
                feed["total_events_received"]
            )
            print("Feed Status:", self.get_feed_status(source))

    def load_from_events(self, events):

        self.feed_data = {}

        for event in events:

            source = event.source_system

            if source not in self.feed_data:
                self.feed_data[source] = {
                    "last_received_at": None,
                    "last_received_sequence": None,
                    "total_events_received": 0
                }

            feed = self.feed_data[source]

            feed["total_events_received"] += 1

            if (feed["last_received_sequence"] is None or event.source_seq > feed["last_received_sequence"]):
                feed["last_received_sequence"] = event.source_seq

            if event.received_at is not None:
                if (feed["last_received_at"] is None or event.received_at > feed["last_received_at"]):
                    feed["last_received_at"] = event.received_at