from flask import Blueprint, request, jsonify,current_app
from marshmallow import ValidationError

from app.schemas.adt_schema import AdtEventSchema
from app.services.adt_service import AdtService
from app.services.adt_monitoring_service import AdtMonitoringService

adt_bp = Blueprint("adt", __name__,url_prefix="/api/v1/adt")

adt_schema = AdtEventSchema()

@adt_bp.route("/events", methods=["POST"])
def receive_adt_event():

    try:
        data = adt_schema.load(
            request.get_json() or {}
        )

        result = AdtService.handle_event(data)

        return jsonify({
            "status": "success",
            "data": result
        }), 200

    except ValidationError as e:

        return jsonify({
            "status": "error",
            "message": "Invalid ADT event data.",
            "errors": e.messages
        }), 400

    except ValueError as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception:

        return jsonify({
            "status": "error",
            "message": "An internal error occurred while processing the ADT event."
        }), 500

@adt_bp.route("/sources", methods=["POST"])
def configure_adt_source():

    data = request.get_json() or {}

    source_system = data.get("source_system")
    start_seq = data.get("start_seq")

    if not source_system or not isinstance(start_seq, int) or isinstance(start_seq, bool) or start_seq < 1:
        return jsonify({
            "status": "error",
            "message": "Valid source_system and positive start_seq are required."
        }), 400

    try:
        source = AdtService.set_start(
            source_system,
            start_seq
        )

        return jsonify({
            "status": "success",
            "message": "ADT source configured successfully.",
            "data": {
                "source_system": source.source_system,
                "last_applied_seq": source.last_applied_seq,
                "feed_state": source.feed_state
            }
        }), 201

    except ValueError as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception:

        return jsonify({
            "status": "error",
            "message": "An internal error occurred."
        }), 500


@adt_bp.route("/sources", methods=["GET"])
def get_adt_sources():

    try:
        sources = AdtMonitoringService.get_sources()

        return jsonify({
            "status": "success",
            "data": sources
        }), 200

    except Exception:

        return jsonify({
            "status": "error",
            "message": "An internal error occurred while retrieving ADT sources."
        }), 500

@adt_bp.route("/events", methods=["GET"])
def get_adt_events():

    try:
        source_system = request.args.get("source_system")

        events = AdtMonitoringService.get_events(source_system)

        return jsonify({
            "status": "success",
            "data": events
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception:

        return jsonify({
            "status": "error",
            "message": "An internal error occurred while retrieving ADT events."
        }), 500

@adt_bp.route("/resend-requests", methods=["GET"])
def get_adt_resend_requests():
    try:
        source_system = request.args.get("source_system")
        status = request.args.get("status")

        resend_requests = AdtMonitoringService.get_resend_requests(
            source_system,
            status
        )

        return jsonify({
            "status": "success",
            "data": resend_requests
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "An internal error occurred while retrieving resend requests."
        }), 500