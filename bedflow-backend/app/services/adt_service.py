from sqlalchemy import select

from app.database.extensions import db
from app.models import ADTEvent, Bed, FeedSource
from app.services import bed_service
from app.utils import clock
from app.utils.errors import NotFoundError
from app.utils.validation import choice, require_int, require_str


EVENT_TYPES = ("admit", "discharge", "transfer")

def register_source(data):

    name=require_str(  data,"source_system",30)
    start_seq= require_int(data.get("start_seq"),"start_seq")
    source=db.session.get(FeedSource,name)
    if source:
        return source,False

    source = FeedSource(source_system=name, last_applied_seq=start_seq - 1, feed_state="ok")
    db.session.add(source)
    db.session.commit()
    return source, True

def _find_event(source_system, seq):

    return db.session.scalar(
        select(ADTEvent).where(
            ADTEvent.source_system == source_system,
            ADTEvent.source_seq == seq
        )
    )

def _build_event(data):
    event_type = choice(data.get("event_type"), EVENT_TYPES, "event_type")
    event = ADTEvent(
        source_system=require_str(data, "source_system", 30),
        source_seq=require_int(data.get("source_seq"), "source_seq"),
        event_type=event_type,
        patient_ref=require_str(data, "patient_ref"),
        applied=False,
    )
    if event_type in ("discharge", "transfer"):
        event.from_bed_id = require_str(data, "from_bed_id", 20)
    if event_type in ("admit", "transfer"):
        event.to_bed_id = require_str(data, "to_bed_id", 20)
    return event

def receive_event(data):
    event=_build_event(data)

    source = db.session.scalar(
    select(FeedSource)
    .where(FeedSource.source_system == event.source_system)
    .with_for_update()
    .execution_options(populate_existing=True)
    )
    if source is None:
        raise NotFoundError("Source not configured. POST /api/adt/sources first.")

    source.last_received_at = clock.utcnow()

    existing = _find_event(
    event.source_system,
    event.source_seq
    )

    if existing or event.source_seq <= source.last_applied_seq:
        db.session.commit()
        return "duplicate", existing

    db.session.add(event)
    db.session.flush()
    _process_in_order(source)


    held = db.session.scalar(
    select(ADTEvent.id)
    .where(
        ADTEvent.source_system == source.source_system,
        ADTEvent.applied.is_(False)
    )
    .limit(1)
        )

    source.feed_state = "degraded state" if held else "ok"
    db.session.commit()
    return ("applied" if event.applied else "held"), event

def _process_in_order(source):
    while True:
        event = _find_event(source.source_system, source.last_applied_seq + 1)
        if event is None or event.applied:
            return
        event.anomaly = apply_event(event)
        event.applied = True
        source.last_applied_seq = event.source_seq
        db.session.flush()

def _lock_bed(bed_id):
    return db.session.scalar(
        select(Bed)
        .where(Bed.bed_id == bed_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


def _already_admitted(patient_ref):
    return db.session.scalar(
        select(Bed.bed_id)
        .where(Bed.status == "occupied", Bed.current_patient_ref == patient_ref)
        .limit(1)
    )


def _is_free_for(bed, patient_ref):
    return bed.status == "available" or (
        bed.status == "reserved" and bed.current_patient_ref in (None, patient_ref)
    )


def apply_event(event):

    patient = event.patient_ref
    if event.event_type == "admit":
        bed = _lock_bed(event.to_bed_id)
        if bed is None:
            return "Bed not found!"
        if _already_admitted(patient):
            return "Patient is already admitted to a bed"
        if not _is_free_for(bed, patient):
            return "Bed not free to make the admit event"
        bed_service.apply_status(bed, "occupied", patient)

    elif event.event_type == "discharge":
        bed = _lock_bed(event.from_bed_id)
        if bed is None:
            return "Bed not found!"
        if bed.status != "occupied" or bed.current_patient_ref != patient:
            return "Discharging without a valid admission"
        bed_service.apply_status(bed, "cleaning")
    else:
        if event.from_bed_id == event.to_bed_id:
            return "Source and destination beds cannot be the same"
        source_bed, target = _lock_bed(event.from_bed_id), _lock_bed(event.to_bed_id)
        if source_bed is None:
            return "Source bed not found!"
        if target is None:
            return "Destination bed not found!"
        if source_bed.status != "occupied" or source_bed.current_patient_ref != patient:
            return "Transfer event without a valid admission"
        if not _is_free_for(target, patient):
            return "Destination bed is not in free state"
        bed_service.apply_status(source_bed, "cleaning")
        bed_service.apply_status(target, "occupied", patient)
    
    
def list_events():
    return db.session.scalars(
        select(ADTEvent).order_by(ADTEvent.source_system, ADTEvent.source_seq)
    ).all()