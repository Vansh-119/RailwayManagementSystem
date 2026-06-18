# Entity-Relationship Diagram — Railway Management System

## Overview

The database consists of **3 entities** with clearly defined relationships enforced through foreign keys.

---

## ER Diagram

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : "makes"
    TRAINS ||--o{ BOOKINGS : "booked on"

    USERS {
        INT user_id PK "Auto-increment primary key"
        VARCHAR username UK "Unique login identifier"
        VARCHAR password "SHA-256 hashed"
        VARCHAR full_name "Display name"
        VARCHAR email UK "Unique email"
        VARCHAR phone "10-15 digits"
        ENUM role "admin or passenger"
        TIMESTAMP created_at "Auto-set on creation"
    }

    TRAINS {
        INT train_id PK "Auto-increment primary key"
        VARCHAR train_number UK "Unique train code"
        VARCHAR train_name "Full train name"
        VARCHAR source "Origin station"
        VARCHAR destination "Terminal station"
        TIME departure_time "Departure HH:MM"
        TIME arrival_time "Arrival HH:MM"
        INT total_seats "Maximum capacity"
        INT available_seats "Currently available"
        DECIMAL fare "Price per seat"
        ENUM train_status "active or cancelled"
    }

    BOOKINGS {
        INT booking_id PK "Auto-increment primary key"
        VARCHAR pnr_number UK "Auto-generated PNR"
        INT user_id FK "References users"
        INT train_id FK "References trains"
        INT num_seats "Number of seats booked"
        DATE booking_date "When booking was made"
        DATE travel_date "Intended travel date"
        ENUM status "confirmed or cancelled"
        DECIMAL total_fare "fare x num_seats"
        TIMESTAMP created_at "Auto-set"
    }
```

---

## Entity Descriptions

### 1. USERS
Stores all registered users (both admins and passengers).

| Attribute    | Purpose                                         |
|-------------|--------------------------------------------------|
| `user_id`   | Unique identifier, auto-incremented              |
| `username`  | Login name, must be unique                        |
| `password`  | Stored as SHA-256 hash (never plain text)         |
| `full_name` | User's display name                               |
| `email`     | Unique email for contact                          |
| `phone`     | Contact number (10-15 digits)                     |
| `role`      | Discriminator: `admin` or `passenger`             |
| `created_at`| Registration timestamp                            |

### 2. TRAINS
Stores all train information managed by admins.

| Attribute         | Purpose                                    |
|------------------|--------------------------------------------|
| `train_id`       | Unique identifier, auto-incremented         |
| `train_number`   | Official train code (e.g., "12301")          |
| `train_name`     | Full name (e.g., "Rajdhani Express")         |
| `source`         | Origin station                               |
| `destination`    | Terminal station                             |
| `departure_time` | Scheduled departure (TIME)                   |
| `arrival_time`   | Scheduled arrival (TIME)                     |
| `total_seats`    | Maximum seat capacity                        |
| `available_seats`| Dynamically adjusted on booking/cancellation |
| `fare`           | Price per seat (DECIMAL for precision)        |
| `train_status`   | `active` or `cancelled`                      |

### 3. BOOKINGS
Stores all ticket reservations, linking users to trains.

| Attribute      | Purpose                                        |
|---------------|------------------------------------------------|
| `booking_id`  | Unique identifier, auto-incremented             |
| `pnr_number`  | Auto-generated unique PNR (format: PNRyymmddXXXXX) |
| `user_id`     | **Foreign Key** → `users.user_id`                |
| `train_id`    | **Foreign Key** → `trains.train_id`              |
| `num_seats`   | Number of seats reserved                         |
| `booking_date`| Date when booking was created                    |
| `travel_date` | Intended date of travel                          |
| `status`      | `confirmed` or `cancelled`                       |
| `total_fare`  | `fare × num_seats` at time of booking             |
| `created_at`  | Timestamp of record creation                     |

---

## Relationships

### USERS → BOOKINGS (One-to-Many)
- A user (passenger) can make **zero or more** bookings.
- Each booking belongs to **exactly one** user.
- **Foreign Key**: `bookings.user_id → users.user_id`
- **ON DELETE CASCADE**: Deleting a user removes all their bookings.

### TRAINS → BOOKINGS (One-to-Many)
- A train can have **zero or more** bookings.
- Each booking references **exactly one** train.
- **Foreign Key**: `bookings.train_id → trains.train_id`
- **ON DELETE CASCADE**: Deleting a train removes all its bookings.

---

## Indexes

| Table      | Index Name        | Columns               | Purpose                          |
|-----------|-------------------|------------------------|----------------------------------|
| `trains`  | `idx_source_dest` | `source, destination`  | Fast route-based searches        |
| `bookings`| `idx_user`        | `user_id`              | Fast lookup of user's bookings   |
| `bookings`| `idx_pnr`         | `pnr_number`           | Fast PNR lookups                 |

---

## Integrity Constraints

1. **Primary Keys** — Every table has an auto-increment `INT` primary key.
2. **Unique Constraints** — `username`, `email`, `train_number`, `pnr_number` are all unique.
3. **Foreign Keys** — `bookings` references both `users` and `trains` with `ON DELETE CASCADE`.
4. **NOT NULL** — All critical columns are `NOT NULL` to prevent incomplete data.
5. **ENUM checks** — `role`, `train_status`, and booking `status` are restricted to allowed values.

---

## Concurrency & Overbooking Prevention

The booking process uses **`SELECT ... FOR UPDATE`** inside a MySQL transaction:

```sql
START TRANSACTION;
SELECT available_seats FROM trains WHERE train_id = ? FOR UPDATE;
-- If available_seats >= requested: proceed
UPDATE trains SET available_seats = available_seats - ? WHERE train_id = ?;
INSERT INTO bookings (...) VALUES (...);
COMMIT;
```

This row-level lock ensures that two concurrent booking attempts for the last available seats will be serialised — the second one will see the updated (decremented) count and fail gracefully rather than overbooking.
