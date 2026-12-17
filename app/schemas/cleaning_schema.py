from marshmallow import Schema, fields

class CleaningTaskSchema(Schema):

    task_id = fields.Integer(dump_only=True)
    bed_id = fields.String(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    due_at = fields.DateTime(dump_only=True)
    completed_at = fields.DateTime(dump_only=True)

    is_completed = fields.Method("get_is_completed")
    is_overdue = fields.Method("get_is_overdue")

    def get_is_completed(self, task):
        return task.is_completed()

    def get_is_overdue(self, task):
        return task.is_overdue()
