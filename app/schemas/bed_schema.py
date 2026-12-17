from marshmallow import Schema, fields, validate, validates_schema, ValidationError, RAISE

class BedSchema(Schema):

    class Meta:
        unknown = RAISE

    bed_id = fields.String(
        required=True,
        validate=validate.Length(min=1, max=20)
    )

    ward = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100)
    )

    room = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50)
    )

    gender_rule = fields.String(
        load_default="any",
        validate=validate.OneOf(["any", "male", "female"])
    )

    isolation_type = fields.String(
        load_default="none",
        validate=validate.OneOf([
            "none", "contact", "droplet", "airborne"
        ])
    )

    status = fields.String(
        load_default="available",
        validate=validate.OneOf(["available", "blocked"])
    )

    status_since = fields.DateTime(dump_only=True)
    current_patient_ref = fields.String(dump_only=True)

class BedInfoUpdateSchema(Schema):

    class Meta:
        unknown = RAISE

    ward = fields.String(
        validate=validate.Length(min=1, max=100)
    )

    room = fields.String(
        validate=validate.Length(min=1, max=50)
    )

    gender_rule = fields.String(
        validate=validate.OneOf(["any", "male", "female"])
    )

    isolation_type = fields.String(
        validate=validate.OneOf([
            "none", "contact", "droplet", "airborne"
        ])
    )

    @validates_schema
    def validate_not_empty(self, data, **kwargs):
        if not data:
            raise ValidationError(
                "At least one bed information field must be provided."
            )

class BedStatusUpdateSchema(Schema):

    class Meta:
        unknown = RAISE

    status = fields.String(
        required=True,
        validate=validate.OneOf(["available", "blocked"])
    )

    