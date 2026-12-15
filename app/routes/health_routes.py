from flask import Blueprint, jsonify
from sqlalchemy import text
from app.extensions import db

health_bp = Blueprint("health", __name__)

@health_bp.route("/api/health",methods=["GET"])
def health_check():
    return jsonify({
        "status": "success",
        "message": "Bed Management System API is running"
    }), 200

@health_bp.route("/api/health/db", methods=["GET"])
def database_health_check():

    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({
            "status": "success",
            "database": "connected"
        }), 200

    except Exception as e:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "database": "disconnected",
            "message": str(e)
        }), 500