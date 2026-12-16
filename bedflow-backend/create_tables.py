from app import create_app
from app.database.extensions import db
from app.models import Bed

app = create_app()

with app.app_context():
    db.create_all()
    print("Tables created successfully!")