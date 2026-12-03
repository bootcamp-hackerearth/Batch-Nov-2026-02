from datetime import datetime

def sort_requests_by_priority(requests):

    pending_requests=[]

    for request in requests:
        if request.status=="pending":
            pending_requests.append(request)

    sorted_requests=sorted(
        pending_requests,key=lambda request:(-(request.priority_score if request.priority_score is not None else 0) , datetime.fromisoformat(request.requested_at)))

    return sorted_requests