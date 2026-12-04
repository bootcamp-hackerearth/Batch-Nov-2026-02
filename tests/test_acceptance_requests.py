from datetime import datetime, timedelta

import storage.json_storage as json_storage
from models.bed import Bed
from models.bed_request import BedRequest
from services.assignment_service import AssignmentService
from services.bed_service import BedService
from services.priority import calculate_priority
from services.priority_queue import sort_requests_by_priority
from services.request_service import RequestService


def setup_isolated_services(tmp_path, monkeypatch):
    
    monkeypatch.setattr(json_storage, "DATA_DIR", tmp_path)
    json_storage.initialize_storage()

    bed_service = BedService.__new__(BedService)
    bed_service.beds = []
    bed_service.file_path = tmp_path / "beds.json"
    bed_service.save_beds()

    request_service = RequestService()
    assignment_service = AssignmentService(bed_service, request_service)
    return bed_service, request_service, assignment_service


def test_t01_occupied_bed_never_offered(tmp_path, monkeypatch):
    bed_service, request_service, assignment_service = setup_isolated_services(
        tmp_path, monkeypatch
    )

    bed_service.add_bed(
        Bed("B101", "ICU", "R101", status="occupied", current_patient_ref="PAT000")
    )
    req = request_service.add_request("PAT001", "high", "none", "ICU", "male")

    candidates = assignment_service.find_compatible_beds(req)
    assert len(candidates) == 0

    assignment_service.assign_bed_to_request(req.request_id)
    request_service.load_requests()
    assert request_service.requests[0].status == "pending"
    assert request_service.requests[0].assigned_bed_id is None


def test_t02_isolation_filter(tmp_path, monkeypatch):
    bed_service, request_service, assignment_service = setup_isolated_services(
        tmp_path, monkeypatch
    )

    bed_service.add_bed(Bed("B101", "ICU", "R101", isolation_type="none"))
    bed_service.add_bed(Bed("B102", "ICU", "R102", isolation_type="droplet"))
    req = request_service.add_request("PAT002", "high", "droplet", "ICU", "male")

    candidates = assignment_service.find_compatible_beds(req)
    assert [bed.bed_id for bed in candidates] == ["B102"]


def test_t07_priority_order():
    now = datetime.now()
    sixty_min_ago = (now - timedelta(minutes=60)).isoformat(timespec="seconds")
    just_now = now.isoformat(timespec="seconds")

    req_urgency_3 = BedRequest(
        request_id="REQ001",
        patient_ref="PAT001",
        urgency=3,
        needs_isolation="none",
        requested_ward="ICU",
        gender="male",
        requested_at=sixty_min_ago,
    )
    req_urgency_4 = BedRequest(
        request_id="REQ002",
        patient_ref="PAT002",
        urgency=4,
        needs_isolation="none",
        requested_ward="ICU",
        gender="male",
        requested_at=just_now,
    )

    req_urgency_3.priority_score = calculate_priority(req_urgency_3)
    req_urgency_4.priority_score = calculate_priority(req_urgency_4)

    assert req_urgency_3.priority_score == 32
    assert req_urgency_4.priority_score == 40

    queue = sort_requests_by_priority([req_urgency_3, req_urgency_4])
    assert [req.request_id for req in queue] == ["REQ002", "REQ001"]