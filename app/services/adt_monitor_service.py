
from datetime import datetime, timedelta
from app.models import ADTEvent


class ADTMonitorService:

    TIMEOUT_MINUTES = 10

    @staticmethod
    def check_feed(source_system):

        latest_event = ADTEvent.query.filter_by(
            source_system=source_system
        ).order_by(
            ADTEvent.received_at.desc()
        ).first()

        if not latest_event:
            return {
                "status": "unknown",
                "message": "No ADT events received from this source"
            }, 200

        current_time = datetime.utcnow()

        time_difference = current_time - latest_event.received_at

        if time_difference > timedelta(minutes=ADTMonitorService.TIMEOUT_MINUTES):
            feed_status = "stale"
        else:
            feed_status = "healthy"

        return {
            "status": "success",
            "data": {
                "source_system": source_system,
                "feed_status": feed_status,
                "last_received_at": latest_event.received_at.isoformat(),
                "timeout_minutes": ADTMonitorService.TIMEOUT_MINUTES
            }
        }, 200
