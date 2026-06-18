# Railway Management System — Project Report

---

## 1. Introduction

### 1.1 Project Title
**Railway Management System**

### 1.2 Objective
To develop a console-based Railway Management System using Python and MySQL that enables:
- **Administrators** to manage train information (add, update, delete, view).
- **Passengers** to register, login, search trains, book tickets, cancel tickets, and view booking history.

### 1.3 Technologies Used

| Technology               | Purpose                              |
|-------------------------|--------------------------------------|
| Python 3.8+             | Application logic                    |
| SQLite (stdlib)         | Embedded relational database         |
| python-dotenv           | Environment variable loading         |
| hashlib (stdlib)        | Password hashing (SHA-256)           |
| abc (stdlib)            | Abstract base classes                |

---

## 2. System Architecture

### 2.1 Architecture Pattern
The project follows a **layered architecture** with clear separation of concerns:

```
┌────────────────────────────────────┐
│           main.py (Entry Point)    │
├────────────────────────────────────┤
│         Services Layer             │
│  (auth_service, admin_service,     │
│   passenger_service)               │
├────────────────────────────────────┤
│          Models Layer              │
│  (User, Admin, Passenger, Train,   │
│   Booking — OOP hierarchy)         │
├────────────────────────────────────┤
│         Database Layer             │
│  (connection pool, schema mgmt)    │
├────────────────────────────────────┤
│         Utilities Layer            │
│  (validators, PNR generator,       │
│   display formatting)              │
├────────────────────────────────────┤
│           SQLite Database              │
└────────────────────────────────────┘
```

### 2.2 Folder Structure

```
RailwayManagementSystem/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── schema.sql              # Standalone SQL schema
├── sample_data.sql         # Seed data (10 trains, sample user)
├── config/
│   └── db_config.py        # Configuration (reads .env)
├── database/
│   ├── connection.py       # Singleton SQLite connection manager
│   └── schema.py           # Programmatic table creation
├── models/
│   ├── base.py             # Abstract BaseModel
│   ├── user.py             # User → Admin, Passenger
│   ├── train.py            # Train model
│   └── booking.py          # Booking model
├── services/
│   ├── auth_service.py     # Register / Login
│   ├── admin_service.py    # Admin menu & handlers
│   └── passenger_service.py# Passenger menu & handlers
├── utils/
│   ├── validators.py       # Input validation
│   ├── pnr_generator.py    # Auto PNR generation
│   └── display.py          # Console formatting
└── docs/
    ├── er_diagram.md        # ER diagram + explanation
    └── project_report.md    # This document
```

---

## 3. OOP Concepts Applied

### 3.1 Abstraction
`BaseModel` (abc.ABC) defines abstract methods `save()`, `delete()`, and `to_dict()` that all domain models must implement.

### 3.2 Inheritance
```
BaseModel
├── User
│   ├── Admin      (adds train management methods)
│   └── Passenger  (adds booking methods)
├── Train
└── Booking
```

### 3.3 Encapsulation
- All model attributes are **private** (prefixed with `_`).
- Access is controlled via `@property` decorators and setters.
- Passwords are never stored in plain text — always SHA-256 hashed.

### 3.4 Polymorphism
- `save()` and `delete()` behave differently in `User`, `Train`, and `Booking`.
- `User._from_row()` returns either an `Admin` or `Passenger` instance depending on the `role` column.

---

## 4. Database Design

### 4.1 Tables
1. **users** — Stores admin and passenger accounts.
2. **trains** — Stores train schedule and capacity information.
3. **bookings** — Stores ticket reservations linking users to trains.

### 4.2 Key Constraints
- **Primary Keys**: `user_id`, `train_id`, `booking_id` (all AUTO_INCREMENT).
- **Unique Keys**: `username`, `email`, `train_number`, `pnr_number`.
- **Foreign Keys**:
  - `bookings.user_id → users.user_id` (ON DELETE CASCADE)
  - `bookings.train_id → trains.train_id` (ON DELETE CASCADE)

### 4.3 ER Diagram
See [er_diagram.md](er_diagram.md) for the full Entity-Relationship diagram with Mermaid visualisation.

---

## 5. Key Features

### 5.1 Admin Features
| Feature       | Description                                     |
|--------------|--------------------------------------------------|
| Add Train    | Create a new train with all schedule/fare info    |
| Update Train | Modify any field; press Enter to keep current     |
| Delete Train | Remove a train (with confirmation prompt)         |
| View Trains  | Display all trains in formatted ASCII table       |

### 5.2 Passenger Features
| Feature         | Description                                          |
|----------------|------------------------------------------------------|
| Register       | Create account with validated email, phone, etc.      |
| Login          | Authenticate with username/password                   |
| Search Trains  | Filter by source/destination (or view all)            |
| Book Ticket    | Select train, seats, date → get PNR                   |
| Cancel Ticket  | Cancel by PNR → seats restored to train               |
| View Bookings  | See all booking history with detailed PNR view        |

### 5.3 Overbooking Prevention
Booking uses `BEGIN IMMEDIATE` inside an SQLite transaction to acquire a database-level lock before checking and decrementing available seats. This prevents race conditions.

### 5.4 Auto PNR Generation
PNR format: `PNR` + `YYMMDD` + `5-random-digits` → e.g., `PNR26061783471`
Provides ~100,000 unique PNRs per day.

---

## 6. SQL Queries Used

### 6.1 DDL (Data Definition)
```sql
CREATE TABLE IF NOT EXISTS users ( ... );
CREATE TABLE IF NOT EXISTS trains ( ... );
CREATE TABLE IF NOT EXISTS bookings ( ... );
```

### 6.2 DML (Data Manipulation)
```sql
-- Insert user
INSERT INTO users (username, password, full_name, email, phone, role)
VALUES (%s, %s, %s, %s, %s, %s);

-- Search trains
SELECT * FROM trains
WHERE train_status = 'active'
  AND LOWER(source) LIKE %s
  AND LOWER(destination) LIKE %s
ORDER BY departure_time;

-- Book ticket (inside transaction)
SELECT available_seats, fare FROM trains WHERE train_id = %s FOR UPDATE;
UPDATE trains SET available_seats = available_seats - %s WHERE train_id = %s;
INSERT INTO bookings (pnr_number, user_id, train_id, ...) VALUES (...);

-- Cancel booking (inside transaction)
SELECT * FROM bookings WHERE pnr_number = %s FOR UPDATE;
UPDATE trains SET available_seats = available_seats + %s WHERE train_id = %s;
UPDATE bookings SET status = 'cancelled' WHERE booking_id = %s;

-- View booking history (JOIN)
SELECT b.*, t.train_number, t.train_name, t.source, t.destination,
       t.departure_time, t.arrival_time
FROM bookings b JOIN trains t ON b.train_id = t.train_id
WHERE b.user_id = %s ORDER BY b.created_at DESC;
```

---

## 7. Exception Handling

| Location             | Exceptions Handled                                    |
|---------------------|-------------------------------------------------------|
| DB Connection       | Connection error — prints helpful message, exits     |
| Registration        | Duplicate key (IntegrityError) — informs user          |
| Booking             | `ValueError` — insufficient seats, train not found     |
| Cancellation        | `ValueError` — wrong PNR, wrong owner, already cancelled|
| All input prompts   | `validate_*` functions reject invalid input with retry |

---

## 8. Sample Data

The project includes `sample_data.sql` with:
- **1 admin** account: `admin` / `admin123`
- **1 passenger** account: `john_doe` / `pass1234`
- **10 trains** based on real Indian Railways routes
- **2 sample bookings** for the test passenger

---

## 9. How to Run

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Steps

```bash
# 1. Navigate to the project directory
cd RailwayManagementSystem

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env with your preferred admin credentials

# 4. Run the application
python main.py
```

The application will automatically:
1. Create the SQLite database file (`railway_management.db`)
2. Create all tables (if not exist)
3. Seed a default admin account from your `.env` settings
4. Show the main menu

---

## 10. Testing Checklist

| Test Case                                | Expected Result                    |
|-----------------------------------------|------------------------------------|
| Admin login with `admin`/`admin123`     | Access admin panel                 |
| Admin adds a new train                  | Train appears in View All Trains   |
| Admin updates train fare                | Fare updated in database           |
| Admin deletes a train                   | Train removed (with confirmation)  |
| Passenger registers                     | New account created                |
| Duplicate username registration         | Error: "Username already taken"    |
| Passenger searches by source            | Matching trains displayed          |
| Passenger books 3 seats                 | PNR generated, available_seats -= 3|
| Passenger books more than available     | Error: "Only N seat(s) available"  |
| Passenger cancels by PNR                | Status = cancelled, seats restored |
| Passenger cancels already cancelled     | Error: "Already cancelled"         |
| Passenger views booking history         | All bookings in table format       |
| Invalid email at registration           | Validation error, re-prompt        |
| Past date for travel                    | Validation error, re-prompt        |

---

## 11. Future Enhancements

1. **Password Salting** — Use `bcrypt` instead of bare SHA-256 for better security.
2. **Payment Gateway Integration** — Add mock payment processing.
3. **Train Schedules** — Support multiple stops with intermediate stations.
4. **Waitlist System** — Implement RAC (Reservation Against Cancellation) and waitlisting.
5. **Web Interface** — Build a Flask/Django frontend on top of the same models.
6. **Email Notifications** — Send booking confirmation emails.
7. **Reports & Analytics** — Admin dashboard with revenue and occupancy reports.

---

## 12. Conclusion

The Railway Management System demonstrates a well-structured Python application with:
- Clean separation of concerns (config → database → models → services → entry point)
- Proper OOP design (abstraction, inheritance, encapsulation, polymorphism)
- Secure configuration management with environment variables
- SQLite integration with transaction safety
- Comprehensive input validation and exception handling
- Production-ready patterns like atomic booking and PNR generation

The modular architecture makes it straightforward to extend with new features or migrate to a web-based interface.
