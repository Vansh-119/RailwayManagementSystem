"""
Database Schema Module
----------------------
Creates all required tables and seeds a default admin account.
Run once at application startup.
"""

import hashlib

from database.connection import DatabaseConnection
from config.db_config import DBConfig


# ---------------------------------------------------------------------------
# Table definitions (executed in order to respect foreign-key dependencies)
# ---------------------------------------------------------------------------

USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password      TEXT    NOT NULL,
    full_name     TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    phone         TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'passenger'
        CHECK(role IN ('admin', 'passenger')),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

TRAINS_TABLE = """
CREATE TABLE IF NOT EXISTS trains (
    train_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    train_number    TEXT    NOT NULL UNIQUE,
    train_name      TEXT    NOT NULL,
    source          TEXT    NOT NULL,
    destination     TEXT    NOT NULL,
    departure_time  TEXT    NOT NULL,
    arrival_time    TEXT    NOT NULL,
    total_seats     INTEGER NOT NULL,
    available_seats INTEGER NOT NULL,
    fare            REAL    NOT NULL,
    train_status    TEXT    NOT NULL DEFAULT 'active'
        CHECK(train_status IN ('active', 'cancelled'))
);
"""

BOOKINGS_TABLE = """
CREATE TABLE IF NOT EXISTS bookings (
    booking_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    pnr_number    TEXT    NOT NULL UNIQUE,
    user_id       INTEGER NOT NULL,
    train_id      INTEGER NOT NULL,
    num_seats     INTEGER NOT NULL DEFAULT 1,
    booking_date  TEXT    NOT NULL,
    travel_date   TEXT    NOT NULL,
    status        TEXT    NOT NULL DEFAULT 'confirmed'
        CHECK(status IN ('confirmed', 'cancelled')),
    total_fare    REAL    NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)  REFERENCES users(user_id)  ON DELETE CASCADE,
    FOREIGN KEY (train_id) REFERENCES trains(train_id) ON DELETE CASCADE
);
"""

ALL_TABLES = [USERS_TABLE, TRAINS_TABLE, BOOKINGS_TABLE]


def create_all_tables():
    """Create every table if it does not already exist."""
    db = DatabaseConnection()
    for ddl in ALL_TABLES:
        db.execute_query(ddl, commit=True)
    print("  [OK] Database tables verified / created.")


def seed_default_admin():
    """
    Insert a default admin account if none exists.

    Credentials are read from environment variables (via .env file):
        ADMIN_USERNAME  (default: admin)
        ADMIN_PASSWORD  (default: admin123)
        ADMIN_EMAIL     (default: admin@railway.com)
    """
    db = DatabaseConnection()
    existing = db.execute_query(
        "SELECT user_id FROM users WHERE role = 'admin' LIMIT 1",
        fetch=True,
    )
    if existing:
        return  # admin already exists

    admin_user = DBConfig.ADMIN_USERNAME
    admin_pass = DBConfig.ADMIN_PASSWORD
    admin_email = DBConfig.ADMIN_EMAIL

    hashed_pw = hashlib.sha256(admin_pass.encode()).hexdigest()
    db.execute_query(
        """
        INSERT INTO users (username, password, full_name, email, phone, role)
        VALUES (?, ?, ?, ?, ?, 'admin')
        """,
        params=(admin_user, hashed_pw, "System Administrator",
                admin_email, "0000000000"),
        commit=True,
    )
    print(f"  [OK] Default admin account created ({admin_user} / ****).")


def initialise_database():
    """Top-level helper called from main.py."""
    print("\n⚙  Initialising database …")
    create_all_tables()
    seed_default_admin()
    print("  [OK] Database ready.\n")
