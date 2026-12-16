from flask import Blueprint,request

from app.routes.common import body, ok

from app.services import bed_service


bp=Blueprint("beds", __name__)

@bp.post("/beds")
def create_bed():
    return ok(bed_service.create_bed(body()),201)


@bp.get("/beds")
def list_beds():
    return ok(bed_service.list_beds(
        request.args.get("ward"),
        request.args.get("status")
    ))

@bp.get("/bed/<bed_id>")
def get_bed(bed_id):
    return ok(bed_service.get_bed(bed_id))

@bp.put("/beds/<bed_id>")
def update_bed(bed_id):
    return ok(
        bed_service.update_bed(bed_id, body())
    )

@bp.patch("/beds/<bed_id>/status")
def change_status(bed_id):
    return ok(
        bed_service.change_status(body(), bed_id)
    )

