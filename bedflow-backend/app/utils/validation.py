from app.utils.errors import ValidationError


def require_str(data, key, max_length=50):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"'{key}' is required and must be a non-empty string.")
    value = value.strip()
    if len(value) > max_length:
        raise ValidationError(f"'{key}' must be at most {max_length} characters.")
    return value


def choice(value, allowed, key):
    value = value.strip().lower() if isinstance(value, str) else value
    if value not in allowed:
        raise ValidationError(f"'{key}' must be one of: {', '.join(allowed)}.")
    return value


def require_int(value, key):
    if isinstance(value, bool) or not str(value).isdigit():
        raise ValidationError(f"'{key}' must be a non-negative integer.")
    return int(value)