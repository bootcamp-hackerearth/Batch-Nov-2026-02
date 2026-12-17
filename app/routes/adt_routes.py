
from flask import Blueprint, request, jsonify
from app.services.adt_service import ADTService
from app.services.adt_monitor_service import ADTMonitorService

adt_bp = Blueprint("adt", __name__)


@adt_bp.route("/adt/events", methods=["POST"])
def receive_adt_event():
    data = request.get_json()

    if not data:
        return jsonify({
            "status": "error",
            "message": "JSON request body is required"
        }), 400

    result, status_code = ADTService.process_event(data)

    return jsonify(result), status_code


@adt_bp.route("/adt/feed/<source_system>", methods=["GET"])
def check_adt_feed(source_system):
    result, status_code = ADTMonitorService.check_feed(source_system)
    return jsonify(result), status_code
