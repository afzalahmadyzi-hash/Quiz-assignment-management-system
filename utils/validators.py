import re
from datetime import datetime

EMAIL_REGEX = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

def is_valid_email(email):
    """Validate standard university email address syntax."""
    if not email or len(email) > 150:
        return False
    return bool(re.match(EMAIL_REGEX, email.strip()))

def is_valid_password(password):
    """
    Validate password complexity:
    At least 6 characters.
    """
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""

def validate_marks_range(marks, total_marks):
    """Ensure submitted marks are non-negative and not greater than maximum allowed."""
    try:
        val = float(marks)
        tot = float(total_marks)
        if val < 0:
            return False, "Marks cannot be negative."
        if val > tot:
            return False, f"Marks ({val}) cannot exceed assessment total marks ({tot})."
        return True, ""
    except (ValueError, TypeError):
        return False, "Invalid numeric format for marks."

def validate_time_window(start_time, deadline):
    """Ensure deadline occurs after start time."""
    if deadline <= start_time:
        return False, "Deadline must be strictly after the start date and time."
    return True, ""
