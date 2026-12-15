from datetime import datetime, timezone

from app.extensions import db
from app.models import (AdtEvent,AdtSource,AdtResendRequest)
from app.services.adt_event_processor import AdtEventProcessor


class AdtService:

    @staticmethod
    def set_start(source_system, start_seq):

        if not source_system or start_seq < 1:
            raise ValueError(
                "Invalid source system or start sequence."
            )

        try:
            existing_source = db.session.get(
                AdtSource,
                source_system
            )

            if existing_source:
                raise ValueError(
                    "ADT source is already configured."
                )

            source = AdtSource(
                source_system=source_system,
                last_applied_seq=start_seq - 1,
                feed_state="healthy"
            )

            db.session.add(source)
            db.session.commit()

            return source

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def handle_event(event_data):

        try:
            source_system = event_data["source_system"]
            source_seq = event_data["source_seq"]

            source = (
                AdtSource.query
                .filter_by(source_system=source_system)
                .with_for_update()
                .first()
            )

            if not source:
                raise ValueError(
                    "ADT source is not configured."
                )

            existing_event = AdtEvent.query.filter_by(
                source_system=source_system,
                source_seq=source_seq
            ).first()

            if existing_event:
                return {
                    "status": "duplicate",
                    "message": "Event has already been received.",
                    "event_id": existing_event.id
                }

            if source_seq <= source.last_applied_seq:
                return {
                    "status": "duplicate",
                    "message": "Event sequence has already been handled."
                }

            # Store the incoming event.
            event = AdtEvent(
                source_system=source_system,
                source_seq=source_seq,
                event_type=event_data["event_type"],
                patient_ref=event_data["patient_ref"],
                from_bed_id=event_data.get("from_bed_id"),
                to_bed_id=event_data.get("to_bed_id"),
                processing_status="received",
                received_at=datetime.now(timezone.utc)
            )

            db.session.add(event)

            source.last_received_at = datetime.now(timezone.utc)

            # Check for missing sequences.
            if source_seq > source.last_applied_seq + 1:

                event.processing_status = "pending"

                missing_sequences = range(
                    source.last_applied_seq + 1,
                    source_seq
                )

                for missing_seq in missing_sequences:

                    existing_event = AdtEvent.query.filter_by(
                        source_system=source_system,
                        source_seq=missing_seq
                    ).first()

                    if existing_event:
                        continue

                    existing_request = AdtResendRequest.query.filter_by(
                        source_system=source_system,
                        missing_seq=missing_seq
                    ).first()

                    if not existing_request:
                        resend_request = AdtResendRequest(
                            source_system=source_system,
                            missing_seq=missing_seq,
                            status="pending"
                        )

                        db.session.add(resend_request)

                source.feed_state = "gap"

                db.session.commit()

                return {
                    "status": "pending",
                    "message": "Missing sequence detected. Resend requested.",
                    "event_id": event.id,
                    "missing_sequences": list(missing_sequences)
                }

            processed_events = []

            while True:

                next_seq = source.last_applied_seq + 1

                next_event = AdtEvent.query.filter_by(
                    source_system=source_system,
                    source_seq=next_seq
                ).first()

                if not next_event:
                    break

                if next_event.processing_status not in (
                    "received",
                    "pending"
                ):
                    break

                anomaly = AdtEventProcessor.process_event(next_event)

                if anomaly:
                    next_event.processing_status = "anomalous"
                    next_event.anomaly = anomaly
                else:
                    next_event.processing_status = "applied"

                next_event.processed_at = datetime.now(timezone.utc)

                source.last_applied_seq = next_seq

                resend_request = AdtResendRequest.query.filter_by(
                    source_system=source_system,
                    missing_seq=next_seq,
                    status="pending"
                ).first()

                if resend_request:
                    resend_request.status = "resolved"
                    resend_request.resolved_at = datetime.now(timezone.utc)

                processed_events.append({
                    "source_seq": next_seq,
                    "status": next_event.processing_status,
                    "anomaly": next_event.anomaly
                })

            remaining_requests = AdtResendRequest.query.filter_by(
                source_system=source_system,
                status="pending"
            ).first()

            source.feed_state = (
                "gap" if remaining_requests else "healthy"
            )

            db.session.commit()

            return {
                "status": "processed",
                "message": "ADT event processing completed.",
                "last_applied_seq": source.last_applied_seq,
                "processed_events": processed_events,
                "feed_state": source.feed_state
            }

        except Exception:
            db.session.rollback()
            raise
