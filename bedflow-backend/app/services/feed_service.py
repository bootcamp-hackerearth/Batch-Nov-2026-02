from datetime import timedelta

from flask import current_app
from sqlalchemy import select

from app.database.extensions import db
from app.models import ADTEvent, FeedSource, Override
from app.utils import clock
from app.utils.errors import StaleFeedError
from app.utils.validation import require_str


def feed_status(source):
    if source.last_received_at is None:
        return "UNKNOWN"
    limit = timedelta(minutes=current_app.config["FEED_STALE_MINUTES"])
    return "STALE" if clock.utcnow() - source.last_received_at > limit else "HEALTHY"


def all_sources():
    return db.session.scalars(select(FeedSource).order_by(FeedSource.source_system)).all()


def guard_stale_feed(data, action):
    stale = [s.source_system for s in all_sources() if feed_status(s) == "STALE"]
    if not stale:
        return
    if data.get("confirm_stale") is not True:
        raise StaleFeedError(stale)
    db.session.add(
        Override(
            action=action,
            stale_sources=", ".join(stale)[:200],
            confirmed_by=require_str(data, "confirmed_by"),
            reason=str(data.get("reason") or "")[:200] or None,
        )
    )


def feed_health():
    result = []
    for source in all_sources():
        held = db.session.scalars(
            select(ADTEvent.source_seq).where(
                ADTEvent.source_system == source.source_system,
                ADTEvent.applied.is_(False),
            )
        ).all()
        missing = (
            [n for n in range(source.last_applied_seq + 1, max(held)) if n not in held]
            if held
            else []
        )
        result.append({
            "source_system": source.source_system,
            "status": feed_status(source),
            "feed_state": source.feed_state,
            "last_applied_seq": source.last_applied_seq,
            "last_received_at": clock.iso(source.last_received_at),
            "held_sequences": sorted(held),
            "resend_requests": missing,
        })
    return result


def list_overrides():
    return db.session.scalars(select(Override).order_by(Override.id)).all()