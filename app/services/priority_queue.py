def sort_requests_by_priority(requests):

    pending_requests = [
        request
        for request in requests
        if request.status == "pending"
    ]

    sorted_requests = sorted(
        pending_requests,
        key=lambda request: (
            -(request.priority_score or 0),
            request.requested_at
        )
    )

    return sorted_requests
