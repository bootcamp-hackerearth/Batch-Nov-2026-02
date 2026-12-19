from flask import Blueprint, jsonify, request

from app.services.forecast_service import WardForecastingService

forecast_bp = Blueprint("forecast", __name__, url_prefix="/api/v1/forecast")

forecast_service = WardForecastingService()

@forecast_bp.route("/<ward>/24-hours", methods=["GET"])
def forecast_24_hours(ward):

    try:
        result = forecast_service.forecast_24_hours(ward)

        return jsonify({
            "status": "success",
            "data": {
                "ward": ward,
                "forecast_hours": 24,
                "forecast_occupied": result
            }
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404


@forecast_bp.route("/<ward>/72-hours", methods=["GET"])
def forecast_72_hours(ward):

    try:
        result = forecast_service.forecast_72_hours(ward)

        return jsonify({
            "status": "success",
            "data": {
                "ward": ward,
                "forecast_hours": 72,
                "forecast_occupied": result
            }
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404


@forecast_bp.route("/<ward>/additional-beds", methods=["GET"])
def additional_beds(ward):

    try:
        hours = request.args.get("hours", default=24, type=int)

        if hours not in (24, 72):
            return jsonify({
                "status": "error",
                "message": "Hours must be either 24 or 72."
            }), 400

        result = forecast_service.get_additional_beds_needed(
            ward,
            hours
        )

        return jsonify({
            "status": "success",
            "data": {
                "ward": ward,
                "forecast_hours": hours,
                "additional_beds_needed": result
            }
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 404
