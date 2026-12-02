class AdtEvent:
    def __init__(self,source_system,source_seq,event_type,patient_ref,from_bed_id=None,to_bed_id=None):
        self.source_system=source_system
        self.source_seq=source_seq
        self.event_type=event_type
        self.patient_ref=patient_ref
        self.from_bed_id=from_bed_id
        self.to_bed_id=to_bed_id
        self.applied=False
        self.anomaly=None

    def __repr__(self):
        return f"AdtEvent({self.source_system},{self.source_seq},{self.event_type},{self.patient_ref})"

    def __eq__(self,value):
        if isinstance(value,AdtEvent):
            if self.source_system==value.source_system and self.source_seq==value.source_seq:
                return True
            else:
                return False
        return False        

class AdmitEvent(AdtEvent):
    def __init__(self, source_system, source_seq,patient_ref,to_bed_id):
        super().__init__(source_system, source_seq,"admit",patient_ref,to_bed_id=to_bed_id)

    def apply_event(self,beds):
        bed=beds[self.to_bed_id]
        if self.applied==True:
            self.anomaly="Duplicate admits event"
        elif bed.status in("available","reserved"):
            bed=beds[self.to_bed_id]
            bed.set_status("occupied",self.patient_ref)
            self.applied=True
        else:
            self.anomaly="Bed not free to make the admit event"
        self.applied=True

class DischargeEvent(AdtEvent):
    def __init__(self, source_system,source_seq,patient_ref,from_bed_id):
        super().__init__(source_system,source_seq,"discharge",patient_ref, from_bed_id=from_bed_id)

    def apply_event(self,beds):
        bed=beds[self.from_bed_id]
        if self.patient_ref==bed.current_patient_ref:
            bed.set_status("cleaning")
        else:
            self.anomaly="Discharginng without admit"
        self.applied=True

class TransferEvent(AdtEvent):
    def __init__(self,source_system,source_seq,patient_ref, from_bed_id, to_bed_id):
        super().__init__(source_system,source_seq,"transfer",patient_ref,from_bed_id=from_bed_id,to_bed_id=to_bed_id)

    def apply_event(self,beds):
        bed_fromid=beds[self.from_bed_id]
        bed_toid=beds[self.to_bed_id]
        if self.patient_ref==bed_fromid.current_patient_ref:
            if bed_toid.status in ("available","reserved"):
                bed_fromid.set_status("cleaning")
                bed_toid.set_status("occupied",self.patient_ref)
            else:
                self.anomaly="Destination bed is not in free state"
        else:
            self.anomaly="Transfer event withouts admit"
        self.applied=True

    
