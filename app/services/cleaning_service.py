
from datetime import datetime
from app.extensions import db
from app.models import Bed, CleaningTask


class CleaningService:

    @staticmethod
    def complete_cleaning(task_id):
        task = db.session.get(CleaningTask, task_id)

        if not task:
            return {
                "status": "error",
                "message": "Cleaning task not found"
            }, 404

        if task.status == "completed":
            return {
                "status": "error",
                "message": "Cleaning task is already completed"
            }, 400

        bed = db.session.get(Bed, task.bed_id)

        if not bed:
            return {
                "status": "error",
                "message": "Bed not found"
            }, 404

        if bed.status != "cleaning":
            return {
                "status": "error",
                "message": "Bed is not in cleaning status"
            }, 400

        try:
            task.status = "completed"
            bed.status = "available"
            bed.status_since = datetime.utcnow()

            db.session.commit()

            return {
                "status": "success",
                "message": "Cleaning completed successfully",
                "data": {
                    "task_id": task.task_id,
                    "bed_id": bed.bed_id,
                    "task_status": task.status,
                    "bed_status": bed.status
                }
            }, 200

        except Exception:
            db.session.rollback()
            return {
                "status": "error",
                "message": "Failed to complete cleaning"
            }, 500
