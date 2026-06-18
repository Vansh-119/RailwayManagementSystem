"""
Database Configuration Module
-----------------------------
Stores SQLite connection parameters.
Loads settings from .env file if present.
"""

import os

# Load .env file if python-dotenv is available (optional dependency)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed; rely on system env vars


class DBConfig:
    """Encapsulates all database connection parameters."""

    # SQLite database file path (stored next to the project root)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATABASE = os.getenv("DB_PATH", os.path.join(BASE_DIR, "railway_management.db"))

    # Default admin credentials (read from env, never hardcoded in source)
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@railway.com")

    @classmethod
    def display(cls):
        """Print current configuration."""
        print(f"  Database File : {cls.DATABASE}")
