from flask import Flask, jsonify
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from app.config import Config
from app.database.extensions import db, migrate
from app.utils.errors import BedFlowError


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("DATABASE_URI is not set. Copy .env.example to .env")

    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("mysql"):
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "pool_pre_ping": True,
            "isolation_level": "READ COMMITTED",
        }

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models 
    from app.routes import blueprints

    for blueprint in blueprints:
        app.register_blueprint(blueprint, url_prefix="/api")

    @app.get("/api/health")
    def health():
        db.session.execute(text("SELECT 1"))
        return jsonify(success=True, status="ok"), 200

    register_error_handlers(app)
    return app


def register_error_handlers(app):
    def error(name, message, status):
        db.session.rollback()
        return jsonify(success=False, error={"type": name, "message": message}), status

    @app.errorhandler(BedFlowError)
    def business_error(exc):
        return error(type(exc).__name__, str(exc), exc.status_code)

    @app.errorhandler(IntegrityError)
    def integrity_error(exc):
        return error("IntegrityError", "Record conflicts with existing data.", 409)

    @app.errorhandler(HTTPException)
    def http_error(exc):
        return error(exc.name, exc.description, exc.code)

    @app.errorhandler(Exception)
    def unexpected_error(exc):
        app.logger.exception(exc)
        return error("InternalServerError", "Unexpected server error.", 500)