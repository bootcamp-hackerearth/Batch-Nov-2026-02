
from flask import Blueprint, jsonify
from app.services.assignment_service import AssignmentService

assignment_bp = Blueprint("assignment", __name__)
assignment_service = AssignmentService()


@assignment_bp.route("/assignments", methods=["POST"])
def assign_next_request():
    try:
        result = assignment_service.assign_next_request()
        return jsonify(result), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@assignment_bp.route("/assignments/<string:request_id>", methods=["POST"])
def assign_specific_request(request_id):
    try:
        result = assignment_service.assign_request(request_id)
        return jsonify(result), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@assignment_bp.route("/assignments", methods=["GET"])
def view_all_assignments():
    try:
        result = assignment_service.view_all_assignments()
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
