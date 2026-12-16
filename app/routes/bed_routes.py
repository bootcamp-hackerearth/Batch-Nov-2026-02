
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.bed import Bed

bed_bp = Blueprint("beds", __name__)


VALID_GENDER_RULES = ["any", "male", "female"]
VALID_ISOLATION_TYPES = ["none", "contact", "droplet", "airborne"]
VALID_STATUSES = ["available", "occupied", "reserved", "cleaning", "blocked"]

# Allowed bed status transitions
STATUS_TRANSITIONS = {
    "available": ["reserved", "blocked"],
    "reserved": ["occupied", "available", "blocked"],
    "occupied": ["cleaning"],
    "cleaning": ["available", "blocked"],
    "blocked": ["available"]
}


# 1. POST /beds - Add a new bed
@bed_bp.route("/beds", methods=["POST"])
def add_bed():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON data is required"}), 400

    required_fields = ["bed_id", "ward", "room"]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    gender_rule = data.get("gender_rule", "any")
    isolation_type = data.get("isolation_type", "none")

    if not isinstance(gender_rule, str) or gender_rule.lower() not in VALID_GENDER_RULES:
        return jsonify({"error": "Invalid gender rule"}), 400

    if not isinstance(isolation_type, str) or isolation_type.lower() not in VALID_ISOLATION_TYPES:
        return jsonify({"error": "Invalid isolation type"}), 400

    bed = Bed(
        bed_id=data["bed_id"],
        ward=data["ward"],
        room=data["room"],
        gender_rule=gender_rule.lower(),
        isolation_type=isolation_type.lower()
    )

    try:
        db.session.add(bed)
        db.session.commit()

        return jsonify({
            "message": "Bed created successfully",
            "bed": bed.to_dict()
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Bed ID already exists"}), 409

@bed_bp.route("/beds", methods=["GET"])
def get_all_beds():

    beds = Bed.query.order_by(Bed.bed_id).all()

    return jsonify({
        "total": len(beds),
        "beds": [bed.to_dict() for bed in beds]
    }), 200

@bed_bp.route("/beds/available", methods=["GET"])
def get_available_beds():

    beds = Bed.query.filter_by(status="available").order_by(Bed.bed_id).all()

    return jsonify({
        "total": len(beds),
        "beds": [bed.to_dict() for bed in beds]
    }), 200


@bed_bp.route("/beds/<string:bed_id>", methods=["GET"])
def get_bed(bed_id):

    bed = db.session.get(Bed, bed_id)

    if bed is None:
        return jsonify({"error": "Bed not found"}), 404

    return jsonify({
        "bed": bed.to_dict()
    }), 200


@bed_bp.route("/beds/<string:bed_id>", methods=["PUT"])
def update_bed(bed_id):

    bed = db.session.get(Bed, bed_id)

    if bed is None:
        return jsonify({"error": "Bed not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "JSON data is required"}), 400

    if "ward" in data:
        if not isinstance(data["ward"], str) or not data["ward"].strip():
            return jsonify({"error": "Invalid ward"}), 400
        bed.ward = data["ward"].strip()

    if "room" in data:
        if not isinstance(data["room"], str) or not data["room"].strip():
            return jsonify({"error": "Invalid room"}), 400
        bed.room = data["room"].strip()

    if "gender_rule" in data:
        value = data["gender_rule"]

        if not isinstance(value, str) or value.lower() not in VALID_GENDER_RULES:
            return jsonify({"error": "Invalid gender rule"}), 400

        bed.gender_rule = value.lower()

    # Update isolation type
    if "isolation_type" in data:
        value = data["isolation_type"]

        if not isinstance(value, str) or value.lower() not in VALID_ISOLATION_TYPES:
            return jsonify({"error": "Invalid isolation type"}), 400

        bed.isolation_type = value.lower()

    try:
        db.session.commit()

        return jsonify({
            "message": "Bed updated successfully",
            "bed": bed.to_dict()
        }), 200

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to update bed"}), 500


# 6. PATCH /beds/<bed_id>/status - Change bed status
@bed_bp.route("/beds/<string:bed_id>/status", methods=["PATCH"])
def change_bed_status(bed_id):

    bed = db.session.get(Bed, bed_id)

    if bed is None:
        return jsonify({"error": "Bed not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON data is required"}), 400

    new_status = data.get("status")

    if not isinstance(new_status, str) or new_status.lower() not in VALID_STATUSES:
        return jsonify({
            "error": "Invalid bed status",
            "valid_statuses": VALID_STATUSES
        }), 400

    new_status = new_status.lower()

    if new_status not in STATUS_TRANSITIONS.get(bed.status, []):
        return jsonify({
            "error": f"Cannot change bed status from {bed.status} to {new_status}"
        }), 409

    patient_ref = data.get("patient_ref")

    if new_status in ["reserved", "occupied"] and not patient_ref:
        return jsonify({
            "error": "patient_ref is required for reserved or occupied status"
        }), 400

    try:
        bed.set_status(new_status, patient_ref)
        db.session.commit()

        return jsonify({
            "message": "Bed status updated successfully",
            "bed": bed.to_dict()
        }), 200

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to update bed status"}), 500
