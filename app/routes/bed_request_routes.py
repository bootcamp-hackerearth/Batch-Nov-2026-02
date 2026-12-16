from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from app.services.bed_request_service import RequestService
from app.services.bed_assignment_service import AssignmentService

from app.schemas.bed_request_schema import BedRequestSchema
from app.schemas.assignment_schema import AssignmentSchema
from app.schemas.bed_schema import BedSchema

from app.exceptions.assignment_exceptions import (
    RequestNotFoundError,
    InvalidRequestStateError,
    NoCompatibleBedError,
    BedAssignmentFailedError
)


bed_request_bp = Blueprint(
    "bed_requests",
    __name__,
    url_prefix="/api/v1/bed-requests"
)

bed_request_schema = BedRequestSchema()
bed_requests_schema = BedRequestSchema(many=True)

assignment_schema = AssignmentSchema()
assignments_schema = AssignmentSchema(many=True)

bed_schema = BedSchema()
beds_schema = BedSchema(many=True)


@bed_request_bp.route("", methods=["POST"])
def create_bed_request():

    try:
        data = bed_request_schema.load(
            request.get_json() or {}
        )

        bed_request = RequestService.create_request(**data)

        return jsonify({
            "status": "success",
            "message": "Bed request created successfully",
            "data": bed_request_schema.dump(bed_request)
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

    except Exception:
        return jsonify({
            "status": "error",
            "message": "An unexpected error occurred while creating the bed request."
        }), 500


@bed_request_bp.route("", methods=["GET"])
def view_all_requests():

    requests = RequestService.get_all_requests()

    return jsonify({
        "status": "success",
        "count": len(requests),
        "data": bed_requests_schema.dump(requests)
    }), 200


@bed_request_bp.route("/<string:request_id>", methods=["GET"])
def view_request(request_id):

    bed_request = RequestService.get_request_by_id(request_id)

    if bed_request is None:
        return jsonify({
            "status": "error",
            "message": "Bed request not found"
        }), 404

    return jsonify({
        "status": "success",
        "data": bed_request_schema.dump(bed_request)
    }), 200


@bed_request_bp.route("/priority-queue", methods=["GET"])
def view_priority_queue():

    requests = RequestService.get_priority_queue()

    return jsonify({
        "status": "success",
        "count": len(requests),
        "data": bed_requests_schema.dump(requests)
    }), 200


@bed_request_bp.route("/<string:request_id>/compatible-beds", methods=["GET"])
def view_compatible_beds(request_id):

    try:
        beds = AssignmentService.view_compatible_beds(request_id)

        return jsonify({
            "status": "success",
            "count": len(beds),
            "data": beds_schema.dump(beds)
        }), 200

    except RequestNotFoundError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404

    except InvalidRequestStateError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except NoCompatibleBedError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404


@bed_request_bp.route("/<string:request_id>/assign", methods=["POST"])
def assign_bed_to_request(request_id):

    try:
        result = AssignmentService.assign_bed_to_request(request_id)

        return jsonify({
            "status": "success",
            "message": "Bed assigned successfully",
            "data": {
                "request": bed_request_schema.dump(result["request"]),
                "bed": bed_schema.dump(result["bed"]),
                "assignment": assignment_schema.dump(result["assignment"])
            }
        }), 200

    except RequestNotFoundError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404

    except InvalidRequestStateError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except NoCompatibleBedError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 409

    except BedAssignmentFailedError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@bed_request_bp.route("/assign-next", methods=["POST"])
def assign_next_request():

    try:
        result = AssignmentService.assign_next_request()

        if result is None:
            return jsonify({
                "status": "success",
                "message": "No pending request can currently be assigned",
                "data": None
            }), 200

        return jsonify({
            "status": "success",
            "message": "Next priority request assigned successfully",
            "data": {
                "request": bed_request_schema.dump(result["request"]),
                "bed": bed_schema.dump(result["bed"]),
                "assignment": assignment_schema.dump(result["assignment"])
            }
        }), 200

    except BedAssignmentFailedError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@bed_request_bp.route("/assignments", methods=["GET"])
def view_assignment_history():

    assignments = AssignmentService.view_assignment_history()

    return jsonify({
        "status": "success",
        "count": len(assignments),
        "data": assignments_schema.dump(assignments)
    }), 200
