from flask import Blueprint, jsonify, request
from app.services.bed_service import BedService

bed_bp = Blueprint("beds", __name__)

@bed_bp.route("/beds", methods=["POST"])
def add_bed():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request body must be valid JSON"
        }), 400

    result, status_code = BedService.add_bed(data)

    return jsonify(result), status_code


@bed_bp.route("/beds", methods=["GET"])
def get_all_beds():
    result, status_code = BedService.get_all_beds()

    return jsonify({
        "status": "success",
        **result
    }), status_code



@bed_bp.route("/beds/available", methods=["GET"])
def get_available_beds():
    result, status_code = BedService.get_available_beds()

    return jsonify({
        "status": "success",
        **result
    }), status_code




@bed_bp.route("/beds/<string:bed_id>", methods=["GET"])
def search_bed(bed_id):
    result, status_code = BedService.search_bed(bed_id)

    return jsonify(result), status_code



@bed_bp.route("/beds/<string:bed_id>", methods=["PUT"])
def update_bed(bed_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request body must be valid JSON"
        }), 400

    result, status_code = BedService.update_bed(bed_id, data)

    return jsonify(result), status_code


@bed_bp.route("/beds/<string:bed_id>/status", methods=["PATCH"])
def update_bed_status(bed_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Request body must be valid JSON"
        }), 400

    new_status = data.get("status")
    patient_ref = data.get("patient_ref")

    result, status_code = BedService.update_bed_status(
        bed_id,
        new_status,
        patient_ref
    )

    return jsonify(result), status_code



@bed_bp.route("/beds/ward/<string:ward>", methods=["GET"])
def get_beds_by_ward(ward):
    result, status_code = BedService.get_beds_by_ward(ward)

    return jsonify(result), status_code




@bed_bp.route("/beds/status/<string:status>", methods=["GET"])
def get_beds_by_status(status):
    result, status_code = BedService.get_beds_by_status(status)

    return jsonify(result), status_code
