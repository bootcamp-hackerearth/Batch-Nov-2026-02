

def sort_request_by_priority(requests):
    pending=[r for r in requests  if r.status=="pending"]

    return sorted(pending, key=lambda r:(-(r.priority_score or 0),r.requested_at))

