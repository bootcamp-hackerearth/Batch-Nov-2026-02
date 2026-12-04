class PatientFlowErrors(Exception):
    pass

class DuplicateEventError(PatientFlowErrors):
    def __init__(self,source_system,source_seq):
        super().__init__(f"Duplicates Event occured:{source_system} and {source_seq}")
        self.source_system=source_system
        self.source_seq=source_seq
