import pytest
from app.extensions import db
from app.models import Bed

def test_add_bed_success(client):

    response = client.post(
        "/api/beds",
        json={
            "bed_id": "B102",
            "ward": "ICU",
            "room": "R102"
        }
    )

    assert response.status_code == 201
    assert response.json["status"] == "success"
    assert response.json["data"]["bed_id"] == "B102"


def test_add_duplicate_bed(client, sample_bed):

    response = client.post(
        "/api/beds",
        json={
            "bed_id": "B101",
            "ward": "ICU",
            "room": "R101"
        }
    )

    assert response.status_code == 409

def test_add_bed_invalid_data(client):

    response = client.post(
        "/api/beds",
        json={
            "bed_id": "B102",
            "ward": "ICU"
        }
    )

    assert response.status_code == 400


def test_view_all_beds(client, sample_bed):

    response = client.get("/api/beds")

    assert response.status_code == 200
    assert response.json["count"] == 1


def test_view_available_beds(client, sample_bed):

    response = client.get("/api/beds/available")

    assert response.status_code == 200
    assert response.json["count"] == 1

    assert response.json["data"][0]["status"] == "available"


def test_search_existing_bed(client, sample_bed):

    response = client.get("/api/beds/B101")

    assert response.status_code == 200
    assert response.json["data"]["bed_id"] == "B101"


def test_search_non_existing_bed(client):

    response = client.get("/api/beds/B999")

    assert response.status_code == 404


def test_update_bed_information(client, sample_bed):

    response = client.patch(
        "/api/beds/B101",
        json={
            "ward": "GENERAL",
            "room": "R201"
        }
    )

    assert response.status_code == 200
    assert response.json["data"]["ward"] == "GENERAL"
    assert response.json["data"]["room"] == "R201"


def test_update_bed_invalid_information(client, sample_bed):

    response = client.patch(
        "/api/beds/B101",
        json={
            "gender_rule": "unknown"
        }
    )

    assert response.status_code == 400


def test_update_bed_empty_data(client, sample_bed):

    response = client.patch(
        "/api/beds/B101",
        json={}
    )

    assert response.status_code == 400


def test_update_non_existing_bed(client):

    response = client.patch(
        "/api/beds/B999",
        json={"ward": "ICU"}
    )

    assert response.status_code == 404


def test_block_bed(client, sample_bed):

    response = client.patch(
        "/api/beds/B101/status",
        json={"status": "blocked"}
    )

    assert response.status_code == 200
    assert response.json["data"]["status"] == "blocked"


def test_invalid_bed_status(client, sample_bed):

    response = client.patch(
        "/api/beds/B101/status",
        json={"status": "occupied"}
    )

    assert response.status_code == 400


def test_unblock_bed(client, sample_bed):

    client.patch(
        "/api/beds/B101/status",
        json={"status": "blocked"}
    )

    response = client.patch(
        "/api/beds/B101/status",
        json={"status": "available"}
    )

    assert response.status_code == 200
    assert response.json["data"]["status"] == "available"


def test_filter_bed_by_ward(client, sample_bed):

    response = client.get("/api/beds/ward/ICU")

    assert response.status_code == 200
    assert response.json["count"] == 1


def test_filter_bed_by_unknown_ward(client):

    response = client.get("/api/beds/ward/UNKNOWN")

    assert response.status_code == 200
    assert response.json["count"] == 0


def test_filter_bed_by_status(client, sample_bed):

    response = client.get("/api/beds/status/available")

    assert response.status_code == 200
    assert response.json["count"] == 1


def test_filter_invalid_status(client):

    response = client.get("/api/beds/status/unknown")

    assert response.status_code == 400


def test_delete_bed(client, sample_bed):

    response = client.delete("/api/beds/B101")

    assert response.status_code == 200
    assert response.json["status"] == "success"

    search_response = client.get("/api/beds/B101")

    assert search_response.status_code == 404


def test_delete_non_existing_bed(client):

    response = client.delete("/api/beds/B999")

    assert response.status_code == 404


def test_cannot_delete_occupied_bed(app, client):

    with app.app_context():

        bed = Bed(
            bed_id="B103",
            ward="ICU",
            room="R103",
            status="occupied",
            current_patient_ref="PAT103"
        )

        db.session.add(bed)
        db.session.commit()

    response = client.delete("/api/beds/B103")

    assert response.status_code == 400
