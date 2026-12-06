
from datetime import datetime

URGENCY_LEVELS = {
    "low": 1,
    "medium": 2,
    "high": 4,
    "critical": 5
}


def calculate_priority(request):

    urgency = request.urgency

    if isinstance(urgency, str):
        urgency = urgency.strip().lower()

        if urgency in URGENCY_LEVELS:
            urgency = URGENCY_LEVELS[urgency]
        elif urgency.isdigit():
            urgency = int(urgency)
        else:
            raise ValueError("Invalid urgency level")

    if not isinstance(urgency, int) or isinstance(urgency, bool):
        raise ValueError("Urgency must be between 1 and 5")

    if urgency < 1 or urgency > 5:
        raise ValueError("Urgency must be between 1 and 5")

    urgency_score = urgency * 10

    requested_at = datetime.fromisoformat(request.requested_at)


    if requested_at.tzinfo is None:
        current_time = datetime.now()
    else:
        current_time = datetime.now(requested_at.tzinfo)

    waiting_duration = current_time - requested_at

    waiting_minutes = max(
        0,
        int(waiting_duration.total_seconds() / 60)
    )

    waiting_score = min(waiting_minutes // 30, 20)

    priority_score = urgency_score + waiting_score

    return priority_score
