"""
Authentication Service
----------------------
Handles passenger registration and user login for both roles.
"""

import sqlite3

from models.user import User, Passenger
from utils.validators import (
    get_validated_input, validate_username, validate_password,
    validate_email, validate_phone, validate_non_empty,
)
from utils.display import print_header, print_success, print_error


def register_passenger():
    """
    Interactive passenger registration flow.

    Returns
    -------
    Passenger | None – the newly created passenger, or None on failure.
    """
    print_header("Passenger Registration")

    username = get_validated_input(
        "  Enter username (3-50 chars, alphanumeric/_): ",
        validate_username,
        "Username must be 3-50 alphanumeric or underscore characters.",
    )

    # Check if username already exists
    if User.get_by_username(username):
        print_error("Username already taken. Please choose another.")
        return None

    password = get_validated_input(
        "  Enter password (min 4 chars): ",
        validate_password,
        "Password must be at least 4 characters.",
    )

    full_name = get_validated_input(
        "  Enter full name: ",
        validate_non_empty,
        "Name cannot be empty.",
    )

    email = get_validated_input(
        "  Enter email: ",
        validate_email,
        "Please enter a valid email address.",
    )

    phone = get_validated_input(
        "  Enter phone (10-15 digits): ",
        validate_phone,
        "Phone must be 10-15 digits.",
    )

    try:
        passenger = Passenger(
            username=username,
            password=User.hash_password(password),
            full_name=full_name,
            email=email,
            phone=phone,
        )
        passenger.save()
        print_success(f"Registration successful! Welcome, {full_name}.")
        return passenger
    except sqlite3.IntegrityError:
        print_error("Username or email is already registered.")
        return None
    except Exception as e:
        print_error(f"Registration failed: {e}")
        return None


def login():
    """
    Interactive login flow for admin and passenger.

    Returns
    -------
    User (Admin | Passenger) | None
    """
    print_header("User Login")

    username = input("  Username: ").strip()
    password = input("  Password: ").strip()

    if not username or not password:
        print_error("Username and password are required.")
        return None

    user = User.authenticate(username, password)
    if user is None:
        print_error("Invalid username or password.")
        return None

    print_success(f"Welcome back, {user.full_name}! (Role: {user.role})")
    return user
