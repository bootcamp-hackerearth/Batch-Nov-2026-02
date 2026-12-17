from app.routes.assignment_routes import bp as assignments
from app.routes.bed_routes import bp as beds
from app.routes.request_routes import bp as requests
from app.routes.adt_routes import bp as adt
from app.routes.cleaning_routes import bp as cleaning


blueprints=(beds,requests,assignments,adt,cleaning)
