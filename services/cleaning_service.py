from models.cleaning_task import CleaningTask

class CleaningManager:
    def __init__(self, beds):
        self.beds = beds
        self.tasks = []
        self.next_task_id = 1

    def find_bed(self, bed_id):
        for bed in self.beds:
            if bed.bed_id == bed_id:
                return bed
        return None

    def create_task(self, bed_id):
        bed = self.find_bed(bed_id)

        if bed is None:
            print("Bed not found!!")
            return

        if bed.status != "occupied":
            print("Cleaning task cannot be created.")
            print("Bed must be occupied before discharge.")
            return

        bed.update_status("cleaning")

        task = CleaningTask(self.next_task_id, bed_id)

        self.tasks.append(task)
        self.next_task_id += 1

        print("Cleaning task created successfully.")
        print("Task ID:", task.task_id)
        print("Bed ID:", task.bed_id)
        print("Due At:", task.due_at)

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

    def complete_task(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                if task.is_completed():
                    print("Task already completed.")
                    return

                task.complete()

                bed = self.find_bed(task.bed_id)

                if bed:
                    bed.update_status("available")

                print("Cleaning completed successfully.")
                print("Completed At:", task.completed_at)
                return

        print("Task not found.")

    def check_overdue(self):
        found = False

        for task in self.tasks:
            if task.is_overdue():
                found = True

                print(
                    "OVERDUE Alert!! | "
                    f"Bed ID: {task.bed_id} | "
                    f"Task ID: {task.task_id}"
                )

        if not found:
            print("No overdue cleaning tasks.")
