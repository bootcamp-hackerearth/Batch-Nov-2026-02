from app.routes.assignment_routes import bp as assignments
from app.routes.bed_routes import bp as beds
from app.routes.request_routes import bp as requests


blueprints=(beds,requests,assignments)
