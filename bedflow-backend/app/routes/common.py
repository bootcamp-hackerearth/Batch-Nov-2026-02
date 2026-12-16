from flask import jsonify, request
from app.utils.errors import ValidationError


def body(required=True):
    if not required and not request.get_data():
        return {}
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object (Content-Type: application/json).")
    return data


def ok(data, status=200, **extra):
    if isinstance(data, (list, tuple)):
        data = [item.to_dict() if hasattr(item, "to_dict") else item for item in data]
    elif hasattr(data, "to_dict"):
        data = data.to_dict()
    return jsonify(success=True, data=data, **extra), status