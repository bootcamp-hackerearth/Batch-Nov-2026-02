from flask import Flask
from config import Config
from app.extensions import db, migrate
from app import models

from app.routes.bed_routes import bed_bp
from app.routes.adt_routes import adt_bp
from app.routes.bed_request_routes import bed_request_bp
from app.routes.ward_occupancy_routes import ward_occupancy_bp
from app.routes.cleaning_routes import cleaning_bp
from app.routes.forecast_routes import forecast_bp
from app.routes.health_routes import health_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)
    
    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(health_bp)
    app.register_blueprint(bed_bp)
    app.register_blueprint(adt_bp)
    app.register_blueprint(bed_request_bp)
    app.register_blueprint(cleaning_bp)
    app.register_blueprint(ward_occupancy_bp)
    app.register_blueprint(forecast_bp)

    return app