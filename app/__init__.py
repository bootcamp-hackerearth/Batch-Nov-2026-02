from flask import Flask
from config import Config
from app.extensions import db, migrate
from app.models import Bed

from app.routes.bed_routes import bed_bp
from app.routes.adt_routes import adt_bp
from app.routes.health_routes import health_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(health_bp)
    app.register_blueprint(bed_bp)
    app.register_blueprint(adt_bp)

    return app