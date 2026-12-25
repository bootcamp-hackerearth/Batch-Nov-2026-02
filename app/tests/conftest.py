
import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    })

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_bed(client):

    response = client.post(
        "/api/beds",
        json={
            "bed_id": "B101",
            "ward": "ICU",
            "room": "R101"
        }
    )

    assert response.status_code == 201

    return response.get_json()["data"]
