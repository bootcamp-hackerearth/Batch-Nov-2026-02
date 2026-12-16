class BedFlowError(Exception):
    status_code = 400


class ValidationError(BedFlowError):
    status_code = 400


class NotFoundError(BedFlowError):
    status_code = 404


class ConflictError(BedFlowError):
    status_code = 409


class RequestNotFoundError(NotFoundError):
    def __init__(self, request_id):
        super().__init__(f"Request not found: {request_id}")


class InvalidRequestStateError(ConflictError):
    def __init__(self, request_id, status):
        super().__init__(f"Request {request_id} is '{status}', expected 'pending'.")


class NoCompatibleBedError(ConflictError):
    def __init__(self, request_id):
        super().__init__(f"No compatible bed available for request {request_id}.")


class BedAssignmentFailedError(ConflictError):
    def __init__(self, bed_id):
        super().__init__(f"Could not reserve bed {bed_id}.")


class StaleFeedError(ConflictError):
    def __init__(self, sources):
        super().__init__(
            f"ADT feed STALE: {', '.join(sources)}. Resend with "
            '"confirm_stale": true and "confirmed_by".'
        )