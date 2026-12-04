
from models.cleaning_task import CleaningTask
import json
from pathlib import Path


class CleaningManager:

    def __init__(self, bed_service):
        self.bed_service = bed_service
        self.beds = bed_service.beds
        self.tasks = []
        self.next_task_id = 1


class CleaningManager:

    def __init__(self, bed_service):
        self.bed_service = bed_service
        self.beds = bed_service.beds
        self.tasks = []

        self.file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "cleaning_tasks.json"
        )

        self.next_task_id = 1
        self.load_tasks()

    # LOAD TASKS FROM JSON
    def load_tasks(self):

        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            self.file_path.write_text("[]", encoding="utf-8")

        with open(self.file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.tasks = [
            CleaningTask.from_dict(item)
            for item in data
        ]

        if self.tasks:
            self.next_task_id = max(
                task.task_id for task in self.tasks
            ) + 1

    # SAVE TASKS TO JSON
    def save_tasks(self):

        data = [
            task.to_dict()
            for task in self.tasks
        ]

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def find_bed(self, bed_id):
        return self.bed_service.search_bed(bed_id)

    def create_task(self, bed_id, patient_ref=None):

        bed = self.find_bed(bed_id)

        if bed is None:
            print("Bed not found!")
            return

        if bed.status != "cleaning":
            print("Cleaning task cannot be created.")
            print("Bed must be in cleaning status.")
            return

        task = CleaningTask(self.next_task_id, bed_id)

        self.tasks.append(task)
        self.next_task_id += 1

        print("Cleaning task created successfully.")
        print("Task ID:", task.task_id)
        print("Bed ID:", task.bed_id)
        print("Due At:", task.due_at)

    def complete_task(self, task_id):

        for task in self.tasks:

            if task.task_id == task_id:

                if task.is_completed():
                    print("Task already completed.")
                    return

                bed = self.find_bed(task.bed_id)

                if bed is None:
                    print("Bed not found!")
                    return

                if bed.status != "cleaning":
                    print("Bed is not in cleaning status!")
                    return

                self.bed_service.update_bed_status(
                    task.bed_id,
                    "available"
                )

                if bed.status == "available":
                    task.complete()
                    print("Cleaning completed successfully.")
                    print("Completed At:", task.completed_at)

                return

        print("Task not found.")

    def view_tasks(self):

        if not self.tasks:
            print("No cleaning tasks found.")
            return

        for task in self.tasks:
            if task.is_completed():
                status = "Completed"
            elif task.is_overdue():
                status = "Overdue"
            else:
                status = "Pending"

            print(
                f"Task ID: {task.task_id} | "
                f"Bed ID: {task.bed_id} | "
                f"Status: {status} | "
                f"Due At: {task.due_at}"
            )

    def check_overdue(self):

        found = False

        for task in self.tasks:

            if task.is_overdue():
                found = True
                print(
                    "OVERDUE Alert! | "
                    f"Bed ID: {task.bed_id} | "
                    f"Task ID: {task.task_id}"
                )

        if not found:
            print("No overdue cleaning tasks.")

