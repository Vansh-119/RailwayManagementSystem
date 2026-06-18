"""
Input Validators
----------------
Reusable validation functions with descriptive error messages.
"""

import re
from datetime import date, datetime


def validate_email(email: str) -> bool:
    """Return True if *email* looks like a valid e-mail address."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Return True if *phone* contains 10–15 digits."""
    return bool(re.match(r"^\d{10,15}$", phone))


def validate_positive_int(value: str) -> bool:
    """Return True if *value* is a positive integer string."""
    try:
        return int(value) > 0
    except (ValueError, TypeError):
        return False


def validate_time(time_str: str) -> bool:
    """Return True if *time_str* is in HH:MM format."""
    try:
        datetime.strptime(time_str, "%H:%M")
        return True
    except ValueError:
        return False


def validate_date(date_str: str) -> bool:
    """Return True if *date_str* is in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_future_date(date_str: str) -> bool:
    """Return True if *date_str* is today or in the future."""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        return d >= date.today()
    except ValueError:
        return False


def validate_fare(value: str) -> bool:
    """Return True if *value* is a valid positive decimal."""
    try:
        return float(value) > 0
    except (ValueError, TypeError):
        return False


def validate_non_empty(value: str) -> bool:
    """Return True if *value* is a non-empty string."""
    return bool(value and value.strip())


def validate_username(username: str) -> bool:
    """Username: 3-50 alphanumeric / underscore characters."""
    return bool(re.match(r"^[a-zA-Z0-9_]{3,50}$", username))


def validate_password(password: str) -> bool:
    """Password must be at least 4 characters."""
    return len(password) >= 4


# ── Prompt-with-validation helper ─────────────────────────────────────

def get_validated_input(prompt: str, validator, error_msg: str = "Invalid input. Try again."):
    """
    Repeatedly prompt the user until *validator(input)* returns True.

    Parameters
    ----------
    prompt    : str      – The input prompt displayed to the user
    validator : callable – A function that takes a string and returns bool
    error_msg : str      – Message shown when validation fails

    Returns
    -------
    str – the validated input string.
    """
    while True:
        value = input(prompt).strip()
        if validator(value):
            return value
        print(f"  ✗ {error_msg}")
