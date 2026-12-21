from app.models import AdtSource, AdtEvent, AdtResendRequest
from datetime import datetime, timezone, timedelta

class AdtMonitoringService:

    @staticmethod
    def get_feed_status(source):

        if source.last_received_at is None:
            return "UNKNOWN"

        last_received = source.last_received_at

        if last_received.tzinfo is None:
            last_received = last_received.replace(
                tzinfo=timezone.utc
            )

        time_difference = (
            datetime.now(timezone.utc) - last_received
        )

        if time_difference > timedelta(minutes=10):
            return "STALE"

        return "HEALTHY"

    @staticmethod
    def get_sources():

        sources = AdtSource.query.order_by(
            AdtSource.source_system
        ).all()

        return [
            {
                "source_system": source.source_system,
                "last_applied_seq": source.last_applied_seq,
                "feed_state": source.feed_state,
                "feed_health": AdtMonitoringService.get_feed_status(source),
                "last_received_at": (
                    source.last_received_at.isoformat()
                    if source.last_received_at
                    else None
                )
            }
            for source in sources
        ]

   
    @staticmethod
    def get_events(source_system=None):
        query = AdtEvent.query

        if source_system is not None:
            if not source_system.strip():
                raise ValueError(
                    "source_system cannot be empty."
                )

            source = AdtSource.query.filter_by(
                source_system=source_system
            ).first()

            if source is None:
                raise ValueError(
                    f"Unknown ADT source system: {source_system}"
                )

            query = query.filter_by(
                source_system=source_system
            )

        events = query.order_by(
            AdtEvent.source_system,
            AdtEvent.source_seq
        ).all()

        return [
            {
                "id": event.id,
                "source_system": event.source_system,
                "source_seq": event.source_seq,
                "event_type": event.event_type,
                "patient_ref": event.patient_ref,
                "from_bed_id": event.from_bed_id,
                "to_bed_id": event.to_bed_id,
                "processing_status": event.processing_status,
                "anomaly": event.anomaly,
                "received_at": event.received_at.isoformat(),
                "processed_at": (
                    event.processed_at.isoformat()
                    if event.processed_at
                    else None
                )
            }
            for event in events
        ]

    @staticmethod
    def get_resend_requests(source_system=None, status=None):

        query = AdtResendRequest.query

        if source_system:
            query = query.filter_by(
                source_system=source_system
            )

        if status:
            query = query.filter_by(
                status=status
            )

        requests = query.order_by(
            AdtResendRequest.source_system,
            AdtResendRequest.missing_seq
        ).all()

        return [
            {
                "id": item.id,
                "source_system": item.source_system,
                "missing_seq": item.missing_seq,
                "status": item.status,
                "requested_at": item.requested_at.isoformat(),
                "resolved_at": (
                    item.resolved_at.isoformat()
                    if item.resolved_at
                    else None
                )
            }
            for item in requests
        ]
