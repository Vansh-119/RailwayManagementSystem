"""
Train Model
-----------
Encapsulates all CRUD and query logic for the trains table.
"""

from models.base import BaseModel
from database.connection import DatabaseConnection


class Train(BaseModel):
    """Represents a train with schedule, capacity, and fare info."""

    def __init__(self, train_id=None, train_number="", train_name="",
                 source="", destination="", departure_time=None,
                 arrival_time=None, total_seats=0, available_seats=None,
                 fare=0.0, train_status="active"):
        self._train_id = train_id
        self._train_number = train_number
        self._train_name = train_name
        self._source = source
        self._destination = destination
        self._departure_time = departure_time
        self._arrival_time = arrival_time
        self._total_seats = total_seats
        self._available_seats = available_seats if available_seats is not None else total_seats
        self._fare = fare
        self._train_status = train_status

    # ── Properties ────────────────────────────────────────────────────
    @property
    def train_id(self):
        return self._train_id

    @property
    def train_number(self):
        return self._train_number

    @property
    def train_name(self):
        return self._train_name

    @property
    def source(self):
        return self._source

    @property
    def destination(self):
        return self._destination

    @property
    def departure_time(self):
        return self._departure_time

    @property
    def arrival_time(self):
        return self._arrival_time

    @property
    def total_seats(self):
        return self._total_seats

    @property
    def available_seats(self):
        return self._available_seats

    @property
    def fare(self):
        return self._fare

    @property
    def train_status(self):
        return self._train_status

    # ── Setters (for admin updates) ───────────────────────────────────
    @train_name.setter
    def train_name(self, value):
        self._train_name = value

    @source.setter
    def source(self, value):
        self._source = value

    @destination.setter
    def destination(self, value):
        self._destination = value

    @departure_time.setter
    def departure_time(self, value):
        self._departure_time = value

    @arrival_time.setter
    def arrival_time(self, value):
        self._arrival_time = value

    @total_seats.setter
    def total_seats(self, value):
        self._total_seats = value

    @available_seats.setter
    def available_seats(self, value):
        self._available_seats = value

    @fare.setter
    def fare(self, value):
        self._fare = value

    @train_status.setter
    def train_status(self, value):
        self._train_status = value

    # ── CRUD ──────────────────────────────────────────────────────────
    def save(self):
        """Insert a new train."""
        db = DatabaseConnection()
        self._train_id = db.execute_query(
            """
            INSERT INTO trains
                (train_number, train_name, source, destination,
                 departure_time, arrival_time, total_seats,
                 available_seats, fare, train_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            params=(
                self._train_number, self._train_name,
                self._source, self._destination,
                self._departure_time, self._arrival_time,
                self._total_seats, self._available_seats,
                self._fare, self._train_status,
            ),
            commit=True,
        )
        return self._train_id

    def update(self):
        """Update an existing train record."""
        if self._train_id is None:
            raise ValueError("Cannot update unsaved train.")
        db = DatabaseConnection()
        db.execute_query(
            """
            UPDATE trains SET
                train_number   = %s, train_name      = %s,
                source         = %s, destination      = %s,
                departure_time = %s, arrival_time     = %s,
                total_seats    = %s, available_seats   = %s,
                fare           = %s, train_status      = %s
            WHERE train_id = %s
            """,
            params=(
                self._train_number, self._train_name,
                self._source, self._destination,
                self._departure_time, self._arrival_time,
                self._total_seats, self._available_seats,
                self._fare, self._train_status,
                self._train_id,
            ),
            commit=True,
        )

    def delete(self):
        """Delete this train from the database."""
        if self._train_id is None:
            raise ValueError("Cannot delete unsaved train.")
        db = DatabaseConnection()
        db.execute_query(
            "DELETE FROM trains WHERE train_id = %s",
            params=(self._train_id,),
            commit=True,
        )

    def to_dict(self):
        return {
            "train_id": self._train_id,
            "train_number": self._train_number,
            "train_name": self._train_name,
            "source": self._source,
            "destination": self._destination,
            "departure_time": str(self._departure_time),
            "arrival_time": str(self._arrival_time),
            "total_seats": self._total_seats,
            "available_seats": self._available_seats,
            "fare": float(self._fare),
            "train_status": self._train_status,
        }

    # ── Availability check ────────────────────────────────────────────
    def check_availability(self, num_seats=1):
        """Return True if enough seats are available."""
        return self._available_seats >= num_seats

    # ── Finders ───────────────────────────────────────────────────────
    @classmethod
    def _from_row(cls, row):
        return cls(
            train_id=row["train_id"],
            train_number=row["train_number"],
            train_name=row["train_name"],
            source=row["source"],
            destination=row["destination"],
            departure_time=row["departure_time"],
            arrival_time=row["arrival_time"],
            total_seats=row["total_seats"],
            available_seats=row["available_seats"],
            fare=row["fare"],
            train_status=row["train_status"],
        )

    @classmethod
    def get_by_id(cls, train_id):
        db = DatabaseConnection()
        rows = db.execute_query(
            "SELECT * FROM trains WHERE train_id = %s", (train_id,), fetch=True
        )
        return cls._from_row(rows[0]) if rows else None

    @classmethod
    def get_by_number(cls, train_number):
        db = DatabaseConnection()
        rows = db.execute_query(
            "SELECT * FROM trains WHERE train_number = %s",
            (train_number,), fetch=True,
        )
        return cls._from_row(rows[0]) if rows else None

    @classmethod
    def get_all(cls):
        db = DatabaseConnection()
        rows = db.execute_query("SELECT * FROM trains ORDER BY train_number", fetch=True)
        return [cls._from_row(r) for r in rows]

    @classmethod
    def search(cls, source=None, destination=None):
        """Search active trains, optionally filtered by source/destination."""
        db = DatabaseConnection()
        query = "SELECT * FROM trains WHERE train_status = 'active'"
        params = []
        if source:
            query += " AND LOWER(source) LIKE %s"
            params.append(f"%{source.lower()}%")
        if destination:
            query += " AND LOWER(destination) LIKE %s"
            params.append(f"%{destination.lower()}%")
        query += " ORDER BY departure_time"
        rows = db.execute_query(query, tuple(params), fetch=True)
        return [cls._from_row(r) for r in rows]
