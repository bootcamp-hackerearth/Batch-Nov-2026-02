import pytest
from datetime import datetime, timedelta
from types import SimpleNamespace
from services.cleaning_service import CleaningManager
from services.adt_feed_monitor import ADTFeedMonitor

class FakeBed:
    def __init__(self):
        self.bed_id = "B101"
        self.status = "cleaning"

class FakeBedService:
    def __init__(self):
        self.beds = [FakeBed()]

    def search_bed(self, bed_id):
        if bed_id == "B101":
            return self.beds[0]
        return None

    def update_bed_status(self, bed_id, status):
        self.beds[0].status = status

@pytest.fixture
def manager(tmp_path):
    service = FakeBedService()

    cleaning = CleaningManager.__new__(CleaningManager)
    cleaning.bed_service = service
    cleaning.beds = service.beds
    cleaning.tasks = []
    cleaning.next_task_id = 1
    cleaning.file_path = tmp_path / "tasks.json"

    return cleaning

@pytest.fixture
def monitor():
    return ADTFeedMonitor(timeout_minutes=10)

def test_cleaning_deadline(manager):
    manager.create_task("B101")
    task = manager.tasks[0]

    assert task.due_at - task.created_at == timedelta(minutes=60)

def test_cleaning_alert(manager, capsys):
    manager.create_task("B101")
    task = manager.tasks[0]
    task.due_at = datetime.now(task.due_at.tzinfo) - timedelta(minutes=61)

    manager.check_overdue()

    assert "OVERDUE Alert!" in capsys.readouterr().out

def test_complete_cleaning(manager):
    manager.create_task("B101")
    manager.complete_task(1)

    assert manager.beds[0].status == "available"
    assert manager.tasks[0].is_completed()

def test_feed_healthy(monitor):
    event = SimpleNamespace(
        source_system="HIS",
        source_seq=1,
        received_at=datetime.now()
    )

    monitor.record_event(event)

    assert monitor.get_feed_status("HIS") == "HEALTHY"

def test_feed_stale(monitor):
    event = SimpleNamespace(
        source_system="HIS",
        source_seq=1,
        received_at=datetime.now() - timedelta(minutes=11)
    )

    monitor.record_event(event)

    assert monitor.get_feed_status("HIS") == "STALE"

def test_reject_stale_feed(monitor, monkeypatch):
    event = SimpleNamespace(
        source_system="HIS",
        source_seq=1,
        received_at=datetime.now() - timedelta(minutes=11)
    )

    monitor.record_event(event)
    monkeypatch.setattr("builtins.input", lambda _: "no")

    result = monitor.check_assignment_allowed("HIS")

    assert result is False