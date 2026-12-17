from app.utils import clock

URGENCY_LEVELS={"low":1 ,"medium":2, "high":4, "critical":5}

def to_urgency_level(urgency):

    if isinstance(urgency,str):
        text=urgency.strip().lower()
        if text in URGENCY_LEVELS:
            return URGENCY_LEVELS[text]
        if text.isdigit():
            urgency= int(text)
    if not isinstance(urgency, int) or isinstance(urgency, bool) or not 1 <= urgency <= 5:
        raise ValueError("Urgency must be 1-5 or low/medium/high/critical")
    return urgency

def calculate_priority(request,now=None):
    now = now or clock.utcnow()
    waiting_minutes = max(0, int((now - request.requested_at).total_seconds() // 60))
    return to_urgency_level(request.urgency) * 10 + min(waiting_minutes // 30, 20)

        
