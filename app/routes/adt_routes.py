
from flask import Blueprint, request, jsonify
import traceback

from app.services.adt_service import AdtService

adt_bp = Blueprint("adt", __name__)

adt_service = AdtService()


@adt_bp.route("/v1/adt", methods=["POST"])
def receive_adt_event():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "error": "Request body must be a JSON object"
            }), 400

        result = adt_service.receive_event(data)

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:
        traceback.print_exc()

        return jsonify({
            "error": str(error)
        }), 500

@adt_bp.route("/v1/monitor", methods=["GET"])
def monitor_adt_feeds():
    try:
        service = AdtService()
        result = service.get_feed_status()

        return jsonify({
            "message": "ADT feed status retrieved successfully",
            "feeds": result
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500