
from flask import Blueprint, request, jsonify

from app.services.bed_request_service import BedRequestService


bed_request_bp = Blueprint("bed_request", __name__)

bed_request_service = BedRequestService()


@bed_request_bp.route("/bed-requests", methods=["POST"])
def create_request():

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body"}), 400

        result = bed_request_service.create_request(data)

        return jsonify({
            "message": "Bed request created successfully",
            "request": result
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@bed_request_bp.route("/bed-requests", methods=["GET"])
def view_all_requests():

    try:
        result = bed_request_service.view_all_requests()

        return jsonify({
            "requests": result
        }), 200

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@bed_request_bp.route("/bed-requests/<string:request_id>", methods=["GET"])
def get_request(request_id):

    try:
        result = bed_request_service.get_request(request_id)

        return jsonify({
            "request": result
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404


@bed_request_bp.route("/bed-requests/<string:request_id>", methods=["PUT"])
def update_request(request_id):

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body"}), 400

        result = bed_request_service.update_request(
            request_id,
            data
        )

        return jsonify({
            "message": "Bed request updated successfully",
            "request": result
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@bed_request_bp.route("/bed-requests/<string:request_id>", methods=["DELETE"])
def cancel_request(request_id):

    try:
        result = bed_request_service.cancel_request(request_id)

        return jsonify({
            "message": "Bed request cancelled successfully",
            "request": result
        }), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except Exception:
        return jsonify({"error": "Internal server error"}), 500
