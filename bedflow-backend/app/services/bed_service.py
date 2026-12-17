from sqlalchemy import func, select

from app.database.extensions import db
from app.models import Bed
from app.models.bed import GENDER_RULES, ISOLATION_TYPES, STATUSES
from app.utils.errors import ConflictError, NotFoundError, ValidationError
from app.utils.validation import choice, require_str

from app.services import cleaning_service

ALLOWED_TRANSITIONS = {
    "available": ("reserved", "blocked"),
    "reserved": ("occupied", "available", "blocked"),
    "occupied": ("cleaning",),
    "cleaning": ("available", "blocked"),
    "blocked": ("available", "cleaning"),
}

def get_bed(bed_id,lock=False):

    query=select(Bed).where(Bed.bed_id==bed_id)

    if lock: 
        query = query.with_for_update().execution_options(populate_existing=True)


    bed=db.session.scalar(query)

    if bed is None:
        raise NotFoundError(f"Bed not found: {bed_id}")

    return bed


def list_beds(ward=None, status=None):

    query=select(Bed).order_by(Bed.bed_id)

    if ward:
        query=query.where(
            func.lower(Bed.ward)==ward.lower()
        )


    if status:
        query=query.where(
            Bed.status==choice(status,STATUSES,"status")
        )

    return db.session.scalars(query).all()

def create_bed(data):
    bed_id = require_str(data, "bed_id", 20)
    if db.session.get(Bed, bed_id):
        raise ConflictError(f"Bed ID already exists: {bed_id}")

    status = choice(data.get("status", "available"), STATUSES, "status")
    patient_ref = None
    if status == "occupied":
        patient_ref = require_str(data, "current_patient_ref")
    elif status == "reserved":
        patient_ref = data.get("current_patient_ref")

    bed = Bed(
        bed_id=bed_id,
        ward=require_str(data, "ward"),
        room=require_str(data, "room", 20),
        gender_rule=choice(data.get("gender_rule", "any"), GENDER_RULES, "gender_rule"),
        isolation_type=choice(data.get("isolation_type", "none"), ISOLATION_TYPES, "isolation_type"),
        status=status,
        current_patient_ref=patient_ref,
    )
    db.session.add(bed)

    db.session.flush()

    if status=="cleaning":
        cleaning_service.ensure_task(bed)
    db.session.commit()
    return bed

def update_bed(bed_id,data):

    bed=get_bed(bed_id, lock=True)
    if "status" in data:
        raise ValidationError(
        "Use PATCH /api/beds/<bed_id>/status to change status."
        )

    if "ward" in data:
        bed.ward = require_str(data, "ward")
    if "room" in data:
        bed.room = require_str(data, "room", 20)
    if "gender_rule" in data:
        bed.gender_rule = choice(data["gender_rule"], GENDER_RULES, "gender_rule")
    if "isolation_type" in data:
        bed.isolation_type = choice(data["isolation_type"], ISOLATION_TYPES, "isolation_type")

    db.session.commit()
    return bed

def apply_status(bed,status,patient_ref=None):
    bed.set_status(status,patient_ref)
    if status == "cleaning":
        cleaning_service.ensure_task(bed)

def change_status(data, bed_id):
    status = choice(data.get("status"), STATUSES, "status")

    bed = get_bed(bed_id, lock=True)

    if status not in ALLOWED_TRANSITIONS[bed.status]:
        raise ConflictError(
            f"Cannot change status from {bed.status} to {status}."
        )
    if status == "available" and cleaning_service.open_task(bed_id):
        raise ConflictError(
        "Bed has an open cleaning task. Complete the task instead."
    )

    patient_ref = data.get("current_patient_ref")

    if status == "occupied":
        patient_ref = require_str(data, "current_patient_ref")

        if bed.current_patient_ref and bed.current_patient_ref != patient_ref:
            raise ConflictError(
                "Bed is reserved for a different patient."
            )
        from app.services import feed_service
        feed_service.guard_stale_feed(data, f"admit to bed {bed_id}")

    apply_status(bed, status, patient_ref)

    db.session.commit()

    return bed


