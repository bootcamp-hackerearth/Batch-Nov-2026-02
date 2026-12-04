class PatientFlowErrors(Exception):
    pass

class DuplicateEventError(PatientFlowErrors):
    def __init__(self,source_system,source_seq):
        super().__init__(f"Duplicates Event occured:{source_system} and {source_seq}")
        self.source_system=source_system
        self.source_seq=source_seq



class RequestAssignmentError(Exception):
    pass


class RequestNotFoundError(RequestAssignmentError):
    def __init__(self, request_id):
        super().__init__(f"Request not found: {request_id}")
        self.request_id = request_id


class InvalidRequestStateError(RequestAssignmentError):
    def __init__(self, request_id, status):
        super().__init__(f"Request {request_id} is '{status}', expected 'pending'.")
        self.request_id = request_id
        self.status = status


class NoCompatibleBedError(RequestAssignmentError):
    def __init__(self, request_id):
        super().__init__(f"No compatible bed available for request {request_id}.")
        self.request_id = request_id


class BedAssignmentFailedError(RequestAssignmentError):
    def __init__(self, bed_id):
        super().__init__(f"Could not reserve bed {bed_id}.")
        self.bed_id = bed_id