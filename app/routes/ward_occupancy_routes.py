
from flask import Blueprint, jsonify

from app.services.ward_occupancy import WardOccupancy

ward_occupancy_bp = Blueprint(
    "ward_occupancy",
    __name__
)

ward_occupancy_service = WardOccupancy()


@ward_occupancy_bp.route(
    "/wards/<string:ward>/occupancy",
    methods=["GET"]
)
def get_ward_occupancy(ward):

    try:
        result = ward_occupancy_service.get_ward_summary(ward)

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@ward_occupancy_bp.route(
    "/wards/occupancy",
    methods=["GET"]
)
def get_all_wards_occupancy():

    try:
        result = ward_occupancy_service.get_all_wards_summary()

        return jsonify(result), 200

    except Exception:
        return jsonify({"error": "Internal server error"}), 500
