from datetime import datetime

URGENCY_SCORES = {
    "critical": 100,
    "high": 70,
    "medium": 40,
    "low": 10
}

def calculate_priority(request):
    if isinstance(request.urgency, int):
        urgency_score = request.urgency * 10
    else:
        urgency_score = URGENCY_SCORES[request.urgency.lower()]

    requested_at=datetime.fromisoformat(request.requested_at)

    current_time=datetime.now()

    waiting_duration=current_time-requested_at

    waiting_minutes = int(
        waiting_duration.total_seconds() / 60
    )

    waiting_score=min(40,waiting_minutes//30)

    priority_score=urgency_score+ waiting_score

    return priority_score


