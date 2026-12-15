from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class BedSchema(Schema):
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
        validate=validate.OneOf([
            "available", "occupied", "reserved",
            "cleaning", "blocked"
        ])
    )

    current_patient_ref = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(min=1, max=50)
    )

    status_since = fields.DateTime(dump_only=True)

    @validates_schema
    def validate_patient_reference(self, data, **kwargs):

        status = data.get("status", "available")
        patient_ref = data.get("current_patient_ref")

        if status in ("reserved", "occupied") and not patient_ref:
            raise ValidationError({
                "current_patient_ref":
                "Patient reference is required for reserved or occupied beds."
            })

        if status not in ("reserved", "occupied") and patient_ref:
            raise ValidationError({
                "current_patient_ref":
                "Patient reference is only allowed for reserved or occupied beds."
            })

class BedInfoUpdateSchema(Schema):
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

    status = fields.String(
        required=True,
        validate=validate.OneOf([
            "available", "occupied", "reserved",
            "cleaning", "blocked"
        ])
    )

    current_patient_ref = fields.String(
        allow_none=True,
        validate=validate.Length(min=1, max=50)
    )

    @validates_schema
    def validate_patient_reference(self,data,**kwargs):

        status = data.get("status")
        patient_ref = data.get("current_patient_ref")

        if status in ("reserved", "occupied") and not patient_ref:
            raise ValidationError({
                "current_patient_ref":
                "Patient reference is required for reserved or occupied beds."
            })

        if status not in ("reserved", "occupied") and patient_ref:
            raise ValidationError({
                "current_patient_ref":
                "Patient reference is only allowed for reserved or occupied beds."
            })
