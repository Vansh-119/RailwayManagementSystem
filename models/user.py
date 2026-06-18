"""
User Models
-----------
User  – base authenticated user
Admin – inherits User; can manage trains
Passenger – inherits User; can book tickets

Demonstrates: inheritance, encapsulation, polymorphism.
"""

import hashlib

from models.base import BaseModel
from database.connection import DatabaseConnection


class User(BaseModel):
    """Base user with authentication and profile data."""

    def __init__(self, user_id=None, username="", password="",
                 full_name="", email="", phone="", role="passenger"):
        self._user_id = user_id
        self._username = username
        self._password = password        # stored as SHA-256 hash
        self._full_name = full_name
        self._email = email
        self._phone = phone
        self._role = role

    # ── Properties (encapsulation) ────────────────────────────────────
    @property
    def user_id(self):
        return self._user_id

    @property
    def username(self):
        return self._username

    @property
    def full_name(self):
        return self._full_name

    @property
    def email(self):
        return self._email

    @property
    def phone(self):
        return self._phone

    @property
    def role(self):
        return self._role

    # ── Password utilities ────────────────────────────────────────────
    @staticmethod
    def hash_password(plain_text: str) -> str:
        """Return SHA-256 hex-digest of *plain_text*."""
        return hashlib.sha256(plain_text.encode()).hexdigest()

    def check_password(self, plain_text: str) -> bool:
        """Verify a plain-text password against the stored hash."""
        return self._password == self.hash_password(plain_text)

    # ── CRUD ──────────────────────────────────────────────────────────
    def save(self):
        """Insert a new user into the database."""
        db = DatabaseConnection()
        self._user_id = db.execute_query(
            """
            INSERT INTO users (username, password, full_name, email, phone, role)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            params=(self._username, self._password, self._full_name,
                    self._email, self._phone, self._role),
            commit=True,
        )
        return self._user_id

    def delete(self):
        """Delete this user from the database."""
        if self._user_id is None:
            raise ValueError("Cannot delete unsaved user.")
        db = DatabaseConnection()
        db.execute_query(
            "DELETE FROM users WHERE user_id = %s",
            params=(self._user_id,),
            commit=True,
        )

    def to_dict(self):
        return {
            "user_id": self._user_id,
            "username": self._username,
            "full_name": self._full_name,
            "email": self._email,
            "phone": self._phone,
            "role": self._role,
        }

    # ── Finders ───────────────────────────────────────────────────────
    @classmethod
    def get_by_id(cls, user_id):
        """Fetch a user by primary key and return the appropriate subclass."""
        db = DatabaseConnection()
        rows = db.execute_query(
            "SELECT * FROM users WHERE user_id = %s", (user_id,), fetch=True
        )
        if not rows:
            return None
        return cls._from_row(rows[0])

    @classmethod
    def get_by_username(cls, username):
        """Fetch a user by username."""
        db = DatabaseConnection()
        rows = db.execute_query(
            "SELECT * FROM users WHERE username = %s", (username,), fetch=True
        )
        if not rows:
            return None
        return cls._from_row(rows[0])

    @classmethod
    def authenticate(cls, username, plain_password):
        """
        Validate credentials and return the user object (Admin or Passenger).
        Returns None on failure.
        """
        user = cls.get_by_username(username)
        if user and user.check_password(plain_password):
            return user
        return None

    @classmethod
    def _from_row(cls, row):
        """Build an Admin or Passenger from a database row dict."""
        role = row["role"]
        klass = Admin if role == "admin" else Passenger
        return klass(
            user_id=row["user_id"],
            username=row["username"],
            password=row["password"],
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            role=role,
        )


# ======================================================================
# Admin (inherits User)
# ======================================================================

class Admin(User):
    """Administrator – can manage trains."""

    def __init__(self, **kwargs):
        kwargs.setdefault("role", "admin")
        super().__init__(**kwargs)

    # Train management is delegated to the Train model;
    # the Admin class is the *identity* that authorises those actions.
    def add_train(self, train):
        """Persist a new Train object."""
        return train.save()

    def update_train(self, train):
        """Update an existing Train object."""
        return train.update()

    def delete_train(self, train):
        """Delete a Train object."""
        return train.delete()

    @staticmethod
    def view_all_trains():
        """Return every train in the system."""
        from models.train import Train
        return Train.get_all()


# ======================================================================
# Passenger (inherits User)
# ======================================================================

class Passenger(User):
    """Passenger – can search trains, book / cancel tickets."""

    def __init__(self, **kwargs):
        kwargs.setdefault("role", "passenger")
        super().__init__(**kwargs)

    @staticmethod
    def search_trains(source=None, destination=None):
        """Search for active trains, optionally filtered by route."""
        from models.train import Train
        return Train.search(source, destination)

    def book_ticket(self, train_id, num_seats, travel_date):
        """Create a booking (delegates to Booking model)."""
        from models.booking import Booking
        return Booking.create_booking(self._user_id, train_id,
                                      num_seats, travel_date)

    def cancel_ticket(self, pnr_number):
        """Cancel a booking by PNR."""
        from models.booking import Booking
        return Booking.cancel_by_pnr(pnr_number, self._user_id)

    def view_bookings(self):
        """Return all bookings for this passenger."""
        from models.booking import Booking
        return Booking.get_by_user(self._user_id)
