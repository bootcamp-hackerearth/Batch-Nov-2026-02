
from flask import Blueprint, jsonify

from app.services.forecast_service import WardForecasting

forecast_bp = Blueprint("forecast", __name__)

forecast_service = WardForecasting()


@forecast_bp.route(
    "/wards/<string:ward>/forecast/24-hours",
    methods=["GET"]
)
def forecast_24_hours(ward):

    try:
        result = forecast_service.forecast_24_hours(ward)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@forecast_bp.route(
    "/wards/<string:ward>/forecast/72-hours",
    methods=["GET"]
)
def forecast_72_hours(ward):

    try:
        result = forecast_service.forecast_72_hours(ward)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except Exception:
        return jsonify({"error": "Internal server error"}), 500
