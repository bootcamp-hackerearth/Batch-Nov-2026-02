from marshmallow import Schema, fields

class AssignmentSchema(Schema):

    assignment_id = fields.String(dump_only=True)
    request_id = fields.String(dump_only=True)
    bed_id = fields.String(dump_only=True)
    assigned_at = fields.DateTime(dump_only=True)
