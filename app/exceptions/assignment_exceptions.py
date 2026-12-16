class RequestNotFoundError(Exception):

    def __init__(self, request_id):
        self.request_id = request_id
        super().__init__(
            f"Bed request '{request_id}' not found."
        )

class InvalidRequestStateError(Exception):

    def __init__(self, request_id, status):
        self.request_id = request_id
        self.status = status
        super().__init__(
            f"Request '{request_id}' cannot be assigned. Current status: {status}."
        )

class NoCompatibleBedError(Exception):

    def __init__(self, request_id):
        self.request_id = request_id
        super().__init__(
            f"No compatible beds available for request '{request_id}'."
        )

class BedAssignmentFailedError(Exception):
    def __init__(self, message="Bed assignment failed."):
        super().__init__(message)
