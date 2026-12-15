from app import create_app
from app.extensions import db
from sqlalchemy import text

app = create_app()

if __name__ == "__main__":

    with app.app_context():
        try:
            db.session.execute(text("SELECT 1"))
            print("MySQL connection successful!")

        except Exception as error:
            print("MySQL connection failed!")
            print(error)

    app.run(debug=True)