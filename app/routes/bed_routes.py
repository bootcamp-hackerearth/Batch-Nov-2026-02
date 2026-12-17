from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from app.services.bed_service import BedService
from app.schemas.bed_schema import BedSchema,BedInfoUpdateSchema,BedStatusUpdateSchema

bed_bp = Blueprint("beds", __name__, url_prefix="/api/beds")

bed_schema = BedSchema()
beds_schema = BedSchema(many=True)
bed_info_update_schema = BedInfoUpdateSchema()
bed_status_schema = BedStatusUpdateSchema()

@bed_bp.route("", methods=["POST"])
def add_bed():
    try:
        data = bed_schema.load(request.get_json() or {})
        bed = BedService.add_bed(data)

        return jsonify({
            "status": "success",
            "message": "Bed added successfully",
            "data": bed_schema.dump(bed)
        }), 201

    except ValidationError as e:
        return jsonify({
            "status": "error",
            "errors": e.messages
        }), 400

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 409


@bed_bp.route("", methods=["GET"])
def view_all_beds():

    beds = BedService.view_all_beds()

    return jsonify({
        "status": "success",
        "count": len(beds),
        "data": beds_schema.dump(beds)
    }), 200


@bed_bp.route("/available", methods=["GET"])
def view_available_beds():

    beds = BedService.view_available_beds()

    return jsonify({
        "status": "success",
        "count": len(beds),
        "data": beds_schema.dump(beds)
    }), 200


@bed_bp.route("/<string:bed_id>", methods=["GET"])
def search_bed(bed_id):

    bed = BedService.search_bed(bed_id)

    if bed is None:
        return jsonify({
            "status": "error",
            "message": "Bed not found"
        }), 404

    return jsonify({
        "status": "success",
        "data": bed_schema.dump(bed)
    }), 200


@bed_bp.route("/<string:bed_id>", methods=["PATCH"])
def update_bed(bed_id):

    try:
        data = bed_info_update_schema.load(
            request.get_json() or {}
        )

        bed = BedService.update_bed(bed_id, data)

        return jsonify({
            "status": "success",
            "message": "Bed information updated successfully",
            "data": bed_schema.dump(bed)
        }), 200

    except ValidationError as e:
        return jsonify({
            "status": "error",
            "errors": e.messages
        }), 400

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404


@bed_bp.route("/<string:bed_id>/status", methods=["PATCH"])
def update_bed_status(bed_id):

    try:
        data = bed_status_schema.load(
            request.get_json() or {}
        )

        bed = BedService.update_bed_status(
            bed_id=bed_id,
            new_status=data["status"]
        )

        return jsonify({
            "status": "success",
            "message": "Bed status updated successfully",
            "data": bed_schema.dump(bed)
        }), 200

    except ValidationError as e:
        return jsonify({
            "status": "error",
            "errors": e.messages
        }), 400

    except ValueError as e:
        status_code = 404 if str(e) == "Bed not found." else 400

        return jsonify({
            "status": "error",
            "message": str(e)
        }), status_code

@bed_bp.route("/ward/<string:ward>", methods=["GET"])
def filter_bed_by_ward(ward):

    beds = BedService.filter_bed_by_ward(ward)

    return jsonify({
        "status": "success",
        "count": len(beds),
        "data": beds_schema.dump(beds)
    }), 200


@bed_bp.route("/status/<string:status>", methods=["GET"])
def filter_bed_by_status(status):

    try:
        beds = BedService.filter_bed_by_status(status)

        return jsonify({
            "status": "success",
            "count": len(beds),
            "data": beds_schema.dump(beds)
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@bed_bp.route("/<string:bed_id>", methods=["DELETE"])
def delete_bed(bed_id):

    try:
        BedService.delete_bed(bed_id)

        return jsonify({
            "status": "success",
            "message": "Bed deleted successfully"
        }), 200

    except ValueError as e:
        error_message = str(e)

        if error_message == "Bed not found.":
            status_code = 404
        elif error_message.startswith("Cannot delete"):
            status_code = 409
        else:
            status_code = 400

        return jsonify({
            "status": "error",
            "message": error_message
        }), status_code