from flask import Blueprint, jsonify

from app.services.ward_occupancy import WardOccupancyService

ward_occupancy_bp = Blueprint(
    "ward_occupancy",
    __name__,
    url_prefix="/api/v1/occupancy"
)

@ward_occupancy_bp.route("/<string:ward>", methods=["GET"])
def get_ward_occupancy(ward):

    try:
        data = WardOccupancyService.get_ward_occupancy(ward)

        return jsonify({
            "status": "success",
            "data": data
        }), 200

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 404