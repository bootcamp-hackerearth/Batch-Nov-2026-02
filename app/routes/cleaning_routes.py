from flask import Blueprint, request, jsonify

from app.services.cleaning_service import CleaningService
from app.services.bed_service import BedService


cleaning_bp = Blueprint(
    "cleaning",
    __name__,
    url_prefix="/api/cleaning"
)

bed_service = BedService()
cleaning_service = CleaningService(bed_service)


# 1. Create cleaning task
@cleaning_bp.route("/tasks", methods=["POST"])
def create_cleaning_task():

    data = request.get_json()

    if not data or not data.get("bed_id"):
        return jsonify({
            "error": "bed_id is required"
        }), 400

    try:
        task = cleaning_service.create_task(
            bed_id=data["bed_id"]
        )

        return jsonify({
            "message": "Cleaning task created successfully",
            "task": task.to_dict()
        }), 201

    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400


# 2. View all cleaning tasks
@cleaning_bp.route("/tasks", methods=["GET"])
def view_cleaning_tasks():

    tasks = cleaning_service.view_tasks()

    return jsonify({
        "total_tasks": len(tasks),
        "tasks": [
            task.to_dict() for task in tasks
        ]
    }), 200


# 3. Complete cleaning task
@cleaning_bp.route("/tasks/<int:task_id>/complete", methods=["PUT"])
def complete_cleaning_task(task_id):

    try:
        task = cleaning_service.complete_task(task_id)

        return jsonify({
            "message": "Cleaning task completed successfully",
            "task": task.to_dict()
        }), 200

    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400


# 4. View overdue cleaning tasks
@cleaning_bp.route("/tasks/overdue", methods=["GET"])
def view_overdue_tasks():

    tasks = cleaning_service.check_overdue()

    return jsonify({
        "total_overdue_tasks": len(tasks),
        "tasks": [
            task.to_dict() for task in tasks
        ]
    }), 200