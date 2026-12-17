from flask import Blueprint, jsonify

from app.services.cleaning_service import CleaningService
from app.schemas.cleaning_schema import CleaningTaskSchema


cleaning_bp = Blueprint(
    "cleaning",
    __name__,
    url_prefix="/api/v1/cleaning"
)

cleaning_schema = CleaningTaskSchema()
cleaning_list_schema = CleaningTaskSchema(many=True)


@cleaning_bp.route("/tasks", methods=["GET"])
def view_all_tasks():

    tasks = CleaningService.view_all_tasks()

    return jsonify({
        "status": "success",
        "count": len(tasks),
        "data": cleaning_list_schema.dump(tasks)
    }), 200


@cleaning_bp.route("/tasks/pending", methods=["GET"])
def view_pending_tasks():

    tasks = CleaningService.view_pending_tasks()

    return jsonify({
        "status": "success",
        "count": len(tasks),
        "data": cleaning_list_schema.dump(tasks)
    }), 200


@cleaning_bp.route("/tasks/overdue", methods=["GET"])
def view_overdue_tasks():

    tasks = CleaningService.view_overdue_tasks()

    return jsonify({
        "status": "success",
        "count": len(tasks),
        "data": cleaning_list_schema.dump(tasks)
    }), 200


@cleaning_bp.route("/tasks/<int:task_id>/complete", methods=["PATCH"])
def complete_cleaning(task_id):

    try:
        task, bed = CleaningService.complete_cleaning(task_id)

        return jsonify({
            "status": "success",
            "message": "Cleaning completed successfully.",
            "data": {
                "task": cleaning_schema.dump(task),
                "bed": {
                    "bed_id": bed.bed_id,
                    "status": bed.status,
                    "current_patient_ref": bed.current_patient_ref
                }
            }
        }), 200

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:
        return jsonify({
            "status": "error",
            "message": "An unexpected error occurred while completing cleaning."
        }), 500
