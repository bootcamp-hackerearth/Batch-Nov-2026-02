
from flask import Blueprint, jsonify
from app.services.cleaning_service import CleaningService

cleaning_bp = Blueprint("cleaning", __name__)


@cleaning_bp.route("/cleaning/<int:task_id>/complete", methods=["PATCH"])
def complete_cleaning(task_id):
    result, status_code = CleaningService.complete_cleaning(task_id)
    return jsonify(result), status_code
