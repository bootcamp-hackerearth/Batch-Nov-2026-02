import pytest

from models.bed import Bed
from services.bed_service import BedService


@pytest.fixture
def bed_service(tmp_path):
   
    service = BedService.__new__(BedService)

    service.beds = []
    service.file_path = tmp_path / "beds.json"

    return service


def create_bed(bed_id="B101", ward="ICU", room="101",
               status="available", isolation_type="none"):
    return Bed(
        bed_id=bed_id,
        ward=ward,
        room=room,
        gender_rule="any",
        isolation_type=isolation_type,
        status=status
    )

def test_add_bed(bed_service):
    bed = create_bed()

    bed_service.add_bed(bed)

    assert len(bed_service.beds) == 1
    assert bed_service.search_bed("B101") is not None

def test_add_duplicate_bed(bed_service):
    bed1 = create_bed()
    bed2 = create_bed()

    bed_service.add_bed(bed1)
    bed_service.add_bed(bed2)

    assert len(bed_service.beds) == 1

def test_search_existing_bed(bed_service):
    bed = create_bed()
    bed_service.add_bed(bed)

    result = bed_service.search_bed("B101")

    assert result is not None
    assert result.bed_id == "B101"

def test_search_non_existing_bed(bed_service):
    result = bed_service.search_bed("B999")

    assert result is None

def test_filter_beds_by_ward(bed_service):
    bed_service.add_bed(create_bed("B101", "ICU", "101"))
    bed_service.add_bed(create_bed("B102", "ICU", "102"))
    bed_service.add_bed(create_bed("B103", "General", "103"))

    result = bed_service.filter_bed_by_ward("ICU")

    assert len(result) == 2
    assert all(bed.ward == "ICU" for bed in result)

def test_update_bed_status_to_reserved(bed_service):
    bed_service.add_bed(create_bed())

    bed_service.update_bed_status("B101", "reserved")

    bed = bed_service.search_bed("B101")

    assert bed.status == "reserved"

def test_reject_invalid_status_transition(bed_service):
    bed_service.add_bed(
        create_bed(status="occupied")
    )

    bed_service.update_bed_status("B101", "available")

    bed = bed_service.search_bed("B101")

    assert bed.status == "occupied"

def test_occupied_bed_requires_patient_reference(bed_service):
    bed_service.add_bed(create_bed())

    bed_service.update_bed_status("B101", "occupied")

    bed = bed_service.search_bed("B101")

    assert bed.status == "available"
    assert bed.current_patient_ref is None


def test_save_and_load_beds(bed_service):
    bed_service.add_bed(create_bed())

    bed_service.beds = []

    bed_service.load_beds()

    assert len(bed_service.beds) == 1
    assert bed_service.beds[0].bed_id == "B101"
    
def test_reject_invalid_bed_status(bed_service):
    bed_service.add_bed(create_bed("B101"))

    bed_service.update_bed_status("B101", "damaged")

    bed = bed_service.search_bed("B101")

    assert bed.status == "available"