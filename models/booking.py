"""
Booking Model
-------------
Handles ticket booking and cancellation with:
  • Auto-generated PNR numbers
  • Atomic seat-reservation (prevents overbooking)
  • Cancellation with seat restoration
"""

from datetime import date

from models.base import BaseModel
from database.connection import DatabaseConnection
from utils.pnr_generator import generate_pnr


class Booking(BaseModel):
    """Represents a ticket booking."""

    def __init__(self, booking_id=None, pnr_number="", user_id=None,
                 train_id=None, num_seats=1, booking_date=None,
                 travel_date=None, status="confirmed", total_fare=0.0,
                 created_at=None):
        self._booking_id = booking_id
        self._pnr_number = pnr_number
        self._user_id = user_id
        self._train_id = train_id
        self._num_seats = num_seats
        self._booking_date = booking_date or date.today()
        self._travel_date = travel_date
        self._status = status
        self._total_fare = total_fare
        self._created_at = created_at

    # ── Properties ────────────────────────────────────────────────────
    @property
    def booking_id(self):
        return self._booking_id

    @property
    def pnr_number(self):
        return self._pnr_number

    @property
    def user_id(self):
        return self._user_id

    @property
    def train_id(self):
        return self._train_id

    @property
    def num_seats(self):
        return self._num_seats

    @property
    def booking_date(self):
        return self._booking_date

    @property
    def travel_date(self):
        return self._travel_date

    @property
    def status(self):
        return self._status

    @property
    def total_fare(self):
        return self._total_fare

    # ── Persistence (BaseModel contract) ──────────────────────────────
    def save(self):
        """Insert this booking (called internally by create_booking)."""
        db = DatabaseConnection()
        self._booking_id = db.execute_query(
            """
            INSERT INTO bookings
                (pnr_number, user_id, train_id, num_seats,
                 booking_date, travel_date, status, total_fare)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            params=(
                self._pnr_number, self._user_id, self._train_id,
                self._num_seats, self._booking_date, self._travel_date,
                self._status, self._total_fare,
            ),
            commit=True,
        )
        return self._booking_id

    def delete(self):
        """Hard-delete a booking record."""
        if self._booking_id is None:
            raise ValueError("Cannot delete unsaved booking.")
        db = DatabaseConnection()
        db.execute_query(
            "DELETE FROM bookings WHERE booking_id = %s",
            params=(self._booking_id,),
            commit=True,
        )

    def to_dict(self):
        return {
            "booking_id": self._booking_id,
            "pnr_number": self._pnr_number,
            "user_id": self._user_id,
            "train_id": self._train_id,
            "num_seats": self._num_seats,
            "booking_date": str(self._booking_date),
            "travel_date": str(self._travel_date),
            "status": self._status,
            "total_fare": float(self._total_fare),
        }

    # ── Core booking operations ───────────────────────────────────────

    @classmethod
    def create_booking(cls, user_id, train_id, num_seats, travel_date):
        """
        Atomically book *num_seats* on *train_id*.

        Uses SELECT … FOR UPDATE inside a transaction to prevent
        overbooking under concurrent access.

        Returns
        -------
        Booking instance on success.

        Raises
        ------
        ValueError  – if not enough seats available.
        """
        db = DatabaseConnection()

        def _txn(conn, cursor):
            # Read the train row (locking handled by BEGIN IMMEDIATE)
            cursor.execute(
                "SELECT available_seats, fare FROM trains "
                "WHERE train_id = ?",
                (train_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError(f"Train with ID {train_id} not found.")

            columns = [desc[0] for desc in cursor.description]
            row_dict = dict(zip(columns, row))
            available = row_dict["available_seats"]
            fare_per_seat = row_dict["fare"]

            if available < num_seats:
                raise ValueError(
                    f"Only {available} seat(s) available, "
                    f"but {num_seats} requested."
                )

            # Decrement available seats
            cursor.execute(
                "UPDATE trains SET available_seats = available_seats - ? "
                "WHERE train_id = ?",
                (num_seats, train_id),
            )

            # Create booking record
            pnr = generate_pnr()
            total_fare = float(fare_per_seat) * num_seats
            cursor.execute(
                """
                INSERT INTO bookings
                    (pnr_number, user_id, train_id, num_seats,
                     booking_date, travel_date, status, total_fare)
                VALUES (?, ?, ?, ?, date('now'), ?, 'confirmed', ?)
                """,
                (pnr, user_id, train_id, num_seats, travel_date, total_fare),
            )
            booking_id = cursor.lastrowid
            return cls(
                booking_id=booking_id, pnr_number=pnr,
                user_id=user_id, train_id=train_id,
                num_seats=num_seats, booking_date=date.today(),
                travel_date=travel_date, status="confirmed",
                total_fare=total_fare,
            )

        return db.execute_transaction(_txn)

    @classmethod
    def cancel_by_pnr(cls, pnr_number, user_id):
        """
        Cancel a booking identified by PNR.

        Restores seats back to the train inside a transaction.

        Returns
        -------
        True on success.

        Raises
        ------
        ValueError – if PNR not found, not owned, or already cancelled.
        """
        db = DatabaseConnection()

        def _txn(conn, cursor):
            cursor.execute(
                "SELECT * FROM bookings WHERE pnr_number = ?",
                (pnr_number,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError(f"No booking found with PNR: {pnr_number}")

            columns = [desc[0] for desc in cursor.description]
            row_dict = dict(zip(columns, row))
            if row_dict["user_id"] != user_id:
                raise ValueError("This booking does not belong to you.")
            if row_dict["status"] == "cancelled":
                raise ValueError("This booking is already cancelled.")

            # Restore seats
            cursor.execute(
                "UPDATE trains SET available_seats = available_seats + ? "
                "WHERE train_id = ?",
                (row_dict["num_seats"], row_dict["train_id"]),
            )

            # Mark booking as cancelled
            cursor.execute(
                "UPDATE bookings SET status = 'cancelled' "
                "WHERE booking_id = ?",
                (row_dict["booking_id"],),
            )
            return True

        return db.execute_transaction(_txn)

    # ── Finders ───────────────────────────────────────────────────────
    @classmethod
    def _from_row(cls, row):
        return cls(
            booking_id=row["booking_id"],
            pnr_number=row["pnr_number"],
            user_id=row["user_id"],
            train_id=row["train_id"],
            num_seats=row["num_seats"],
            booking_date=row["booking_date"],
            travel_date=row["travel_date"],
            status=row["status"],
            total_fare=row["total_fare"],
            created_at=row.get("created_at"),
        )

    @classmethod
    def get_by_pnr(cls, pnr_number):
        db = DatabaseConnection()
        rows = db.execute_query(
            "SELECT * FROM bookings WHERE pnr_number = %s",
            (pnr_number,), fetch=True,
        )
        return cls._from_row(rows[0]) if rows else None

    @classmethod
    def get_by_user(cls, user_id):
        """Return all bookings for a given user, most recent first."""
        db = DatabaseConnection()
        rows = db.execute_query(
            """
            SELECT b.*, t.train_number, t.train_name,
                   t.source, t.destination,
                   t.departure_time, t.arrival_time
            FROM bookings b
            JOIN trains t ON b.train_id = t.train_id
            WHERE b.user_id = %s
            ORDER BY b.created_at DESC
            """,
            (user_id,), fetch=True,
        )
        return rows  # return raw dicts for rich display
