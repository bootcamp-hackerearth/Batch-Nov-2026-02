from datetime import datetime, timezone

URGENCY_MAP = {
    "low": 1,
    "medium": 2,
    "high": 4,
    "critical": 5
}

def calculate_priority(request):

    urgency = str(request.urgency).strip().lower()

    if urgency.isdigit():
        urgency_value = int(urgency)
    else:
        urgency_value = URGENCY_MAP.get(urgency)

    if urgency_value is None or not 1 <= urgency_value <= 5:
        raise ValueError("Invalid urgency level.")

    requested_at = request.requested_at

    if requested_at.tzinfo is None:
        requested_at = requested_at.replace(tzinfo=timezone.utc)

    current_time = datetime.now(timezone.utc)

    waiting_minutes = max(0,int((current_time - requested_at).total_seconds() / 60))

    waiting_score = min(waiting_minutes // 30, 20)

    return (urgency_value * 10) + waiting_score
