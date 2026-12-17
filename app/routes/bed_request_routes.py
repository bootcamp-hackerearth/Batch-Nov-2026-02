
from flask import Blueprint, request, jsonify
from app.services.bed_request_service import BedRequestService

bed_request_bp = Blueprint("bed_request", __name__)


@bed_request_bp.route("/bed-requests", methods=["POST"])
def create_bed_request():
    data = request.get_json()

    if not data:
        return jsonify({
            "status": "error",
            "message": "JSON request body is required"
        }), 400

    result, status_code = BedRequestService.create_request(data)

    return jsonify(result), status_code


@bed_request_bp.route("/bed-requests/waiting", methods=["GET"])
def get_waiting_requests():
    result, status_code = BedRequestService.get_waiting_requests()

    return jsonify(result), status_code

@bed_request_bp.route("/bed-requests/<int:request_id>/assign", methods=["POST"])
def assign_bed(request_id):
    result, status_code = BedRequestService.assign_bed(request_id)

    return jsonify(result), status_code

@bed_request_bp.route("/bed-requests/<int:request_id>/cancel", methods=["PATCH"])
def cancel_bed_request(request_id):
    result, status_code = BedRequestService.cancel_request(request_id)

    return jsonify(result), status_code
