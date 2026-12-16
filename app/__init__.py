from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, migrate
from app.models.bed import Bed
from app.routes.bed_routes import bed_bp
from app.models.adt_event import AdtEvent
from app.models.cleaning_task import CleaningTask
from app.routes.adt_routes import adt_bp
from app.models.adt_source import AdtSource
from app.models.adt_resend_request import AdtResendRequest
from app.models.bed_request import BedRequest
from app.routes.bed_request_routes import bed_request_bp
from app.models.bed_assignment import Assignment
from app.routes.assignment_routes import assignment_bp
from app.routes.cleaning_routes import cleaning_bp
from app.routes.ward_occupancy_routes import ward_occupancy_bp
from app.routes.forecast_routes import forecast_bp

def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)
    
    db.init_app(app)

    migrate.init_app(app, db)

    CORS(app)
    app.register_blueprint(bed_bp, url_prefix="/api")
    app.register_blueprint(adt_bp, url_prefix="/api")
    app.register_blueprint(bed_request_bp, url_prefix="/api")
    app.register_blueprint(assignment_bp,url_prefix="/api")
    app.register_blueprint(cleaning_bp,url_prefix="/api")
    app.register_blueprint(ward_occupancy_bp,url_prefix="/api")
    app.register_blueprint(forecast_bp, url_prefix="/api")
    return app