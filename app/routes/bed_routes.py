
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.bed import Bed

bed_bp = Blueprint("beds", __name__)


@bed_bp.route("/beds", methods=["POST"])
def add_bed():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    required_fields = ["bed_id", "ward", "room"]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "error": f"{field} is required"
            }), 400

    gender_rule = data.get("gender_rule", "any").lower()
    isolation_type = data.get("isolation_type", "none").lower()

    if gender_rule not in ["any", "male", "female"]:
        return jsonify({"error": "Invalid gender rule"}), 400

    if isolation_type not in ["none", "contact", "droplet", "airborne"]:
        return jsonify({"error": "Invalid isolation type"}), 400

    bed = Bed(
        bed_id=data["bed_id"],
        ward=data["ward"],
        room=data["room"],
        gender_rule=gender_rule,
        isolation_type=isolation_type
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

        return jsonify({
            "error": "Bed ID already exists"
        }), 409


@bed_bp.route("/beds", methods=["GET"])
def get_all_beds():

    beds = Bed.query.all()

    return jsonify({
        "total": len(beds),
        "beds": [bed.to_dict() for bed in beds]
    }), 200
