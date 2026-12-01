class PatientFlowErrors(Exception):
    pass

class DuplicateEventError(PatientFlowErrors):
    def __init__(self,source_system,source_seq):
        super().__init__(f"Duplicates Event occured:{source_system} and {source_seq}")
        self.source_system=source_system
        self.source_seq=source_seq

class SequenceOrderError(PatientFlowErrors):
    def __init__(self,source_system,missing):
        super().__init__(f"Sequence order error occured:{source_system} and {missing}")
        self.source_system=source_system
        self.missing=missing

class UnknownBedError(PatientFlowErrors):
    def __init__(self,bed_id):
        super().__init__(f"Unknown Bed ID:{bed_id}")
        self.bed_id=bed_id