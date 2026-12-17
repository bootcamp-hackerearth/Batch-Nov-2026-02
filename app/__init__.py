from flask import Flask
from flask_cors import CORS
from app.extensions import db, migrate
from app.config import config as config_by_name
from app.extensions import db

def create_app(config_name="development"):
    app = Flask(__name__)

    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    CORS(app)

    from app.routes.health_routes import health_bp
    from app.routes.bed_routes import bed_bp
    from app.routes.patient_routes import patient_bp
    from app.routes.cleaning_routes import cleaning_bp
    from app.routes.adt_routes import adt_bp
    from app.routes.bed_request_routes import bed_request_bp

    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(bed_bp, url_prefix="/api/v1")
    app.register_blueprint(patient_bp, url_prefix="/api/v1")
    app.register_blueprint(cleaning_bp, url_prefix="/api/v1")
    app.register_blueprint(adt_bp, url_prefix="/api/v1")
    app.register_blueprint(bed_request_bp, url_prefix="/api/v1")

    return app
