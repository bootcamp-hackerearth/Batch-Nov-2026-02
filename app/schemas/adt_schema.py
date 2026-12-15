from marshmallow import (Schema,fields,validate,validates_schema,ValidationError)

class AdtEventSchema(Schema):

    source_system = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50)
    )

    source_seq = fields.Integer(
        required=True,
        validate=validate.Range(min=1)
    )

    event_type = fields.String(
        required=True,
        validate=validate.OneOf([
            "admit",
            "discharge",
            "transfer"
        ])
    )

    patient_ref = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50)
    )

    from_bed_id = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(min=1, max=20)
    )

    to_bed_id = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(min=1, max=20)
    )

    @validates_schema
    def validate_bed_fields(self, data, **kwargs):

        event_type = data.get("event_type")
        from_bed = data.get("from_bed_id")
        to_bed = data.get("to_bed_id")

        if event_type == "admit":
            if not to_bed:
                raise ValidationError({
                    "to_bed_id": "Destination bed is required for admit."
                })

            if from_bed:
                raise ValidationError({
                    "from_bed_id": "Source bed is not allowed for admit."
                })

        elif event_type == "discharge":
            if not from_bed:
                raise ValidationError({
                    "from_bed_id": "Source bed is required for discharge."
                })

            if to_bed:
                raise ValidationError({
                    "to_bed_id": "Destination bed is not allowed for discharge."
                })

        elif event_type == "transfer":
            if not from_bed or not to_bed:
                raise ValidationError(
                    "Both source and destination beds are required for transfer."
                )
