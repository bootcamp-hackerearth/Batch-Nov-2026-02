import pytest
from models.bed import Bed
from models.adt_event import AdmitEvent,DischargeEvent
from services.patient_flow import EventLog,PatientFlowService

@pytest.fixture
def service(tmp_path):
    bed=Bed(
        bed_id="B001",
        ward="Ward-A",
        room="R001"
    )

    beds=[bed]
    log=EventLog()
    service=PatientFlowService(beds,log)

    service.file_path=tmp_path/"patienttest.json"
    service.log=EventLog()
    service.last_applied={}
    service.feed_state={}
    service.resend_requests=[]

    service.set_start("EHR",10)
    return service,bed

def test_outoforder(service):
    service,bed=service

    admit=AdmitEvent(
        source_system="EHR",
        source_seq=10,
        patient_ref="P001",
        to_bed_id="B001"
    )

    discharge=DischargeEvent(
        source_system="EHR",
        source_seq=11,
        patient_ref="P001",
        from_bed_id="B001"
    )

    result=service.handle(discharge)

    assert result=="held event"
    assert discharge.applied is False
    assert service.last_applied["EHR"]==9

    result=service.handle(admit)

    assert result=="applied"
    assert admit.applied is True
    assert discharge.applied is True
    assert service.last_applied["EHR"]==11

    assert bed.status=="cleaning"
    assert bed.current_patient_ref is None
    assert admit.anomaly is None
    assert discharge.anomaly is None


def test_duplicatee(service):
    service,bed=service

    event=AdmitEvent(
        source_system="EHR",
        source_seq=10,
        patient_ref="P001",
        to_bed_id="B001"
    )

    result1=service.handle(event)
    result2=service.handle(event)

    assert result1=="applied"
    assert result2=="ignored"
    assert len(service.log.events)==1
    assert service.last_applied["EHR"]==10
    assert bed.status=="occupied"
    assert bed.current_patient_ref=="P001"