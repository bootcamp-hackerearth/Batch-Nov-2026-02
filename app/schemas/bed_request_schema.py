from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class BedRequestSchema(Schema):

    request_id = fields.String(dump_only=True)
    status = fields.String(dump_only=True)
    requested_at = fields.DateTime(dump_only=True)
    assigned_bed_id = fields.String(dump_only=True)
    priority_score = fields.Integer(dump_only=True)

    patient_ref = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50)
    )

    urgency = fields.Raw(
        required=True
    )

    needs_isolation = fields.String(
        load_default="none"
    )

    requested_ward = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100)
    )

    gender = fields.String(
        required=True
    )

    @validates_schema
    def validate_request_data(self, data, **kwargs):

        urgency = data.get("urgency")

        if isinstance(urgency, bool):
            raise ValidationError({
                "urgency": "Invalid urgency."
            })

        if isinstance(urgency, int):
            if not 1 <= urgency <= 5:
                raise ValidationError({
                    "urgency": "Urgency must be between 1 and 5."
                })

            data["urgency"] = str(urgency)

        elif isinstance(urgency, str):
            urgency = urgency.strip().lower()

            if urgency not in (
                "low", "medium", "high", "critical",
                "1", "2", "3", "4", "5"
            ):
                raise ValidationError({
                    "urgency": "Invalid urgency level."
                })

            data["urgency"] = urgency

        else:
            raise ValidationError({
                "urgency": "Urgency must be an integer or string."
            })

        data["patient_ref"] = data["patient_ref"].strip()
        data["requested_ward"] = data["requested_ward"].strip()
        data["gender"] = data["gender"].strip().lower()
        data["needs_isolation"] = data["needs_isolation"].strip().lower()

        if not data["patient_ref"]:
            raise ValidationError({
                "patient_ref": "Patient reference cannot be empty."
            })

        if not data["requested_ward"]:
            raise ValidationError({
                "requested_ward": "Requested ward cannot be empty."
            })

        if data["gender"] not in ("male", "female"):
            raise ValidationError({
                "gender": "Gender must be male or female."
            })

        if data["needs_isolation"] not in (
            "none", "contact", "droplet", "airborne"
        ):
            raise ValidationError({
                "needs_isolation": "Invalid isolation level."
            })
