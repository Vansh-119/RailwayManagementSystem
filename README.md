# 🚂 Railway Management System

A console-based Railway Management System built with **Python** and **SQLite** that enables administrators to manage trains and passengers to book tickets.

---

## ✨ Features

### 👤 Admin
- **Add / Update / Delete Trains** — Full CRUD with validation
- **View All Trains** — Formatted ASCII table display

### 🎫 Passenger
- **Register & Login** — Secure account with hashed passwords
- **Search Trains** — Filter by source/destination
- **Book Tickets** — Atomic seat reservation with auto-generated PNR
- **Cancel Tickets** — Instant seat restoration by PNR
- **View Booking History** — Detailed booking cards

### 🔒 Security
- SHA-256 password hashing (no plain-text storage)
- Environment variable-based configuration (`.env`)
- No hardcoded credentials in source code
- SQLite database file excluded from version control

---

## 🛠️ Tech Stack

| Technology        | Purpose                        |
|-------------------|--------------------------------|
| Python 3.8+       | Application logic              |
| SQLite (stdlib)   | Embedded relational database   |
| python-dotenv     | Environment variable loading   |
| hashlib (stdlib)  | Password hashing (SHA-256)     |
| abc (stdlib)      | Abstract base classes (OOP)    |

---

## 📁 Project Structure

```
RailwayManagementSystem/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── .env.example            # Environment variable template
├── .gitignore              # Git exclusions
├── config/
│   └── db_config.py        # Configuration (reads .env)
├── database/
│   ├── connection.py       # Singleton SQLite connection manager
│   └── schema.py           # Table creation & admin seeding
├── models/
│   ├── base.py             # Abstract BaseModel (ABC)
│   ├── user.py             # User → Admin, Passenger (inheritance)
│   ├── train.py            # Train model
│   └── booking.py          # Booking model (atomic transactions)
├── services/
│   ├── auth_service.py     # Registration & login flows
│   ├── admin_service.py    # Admin menu & train management
│   └── passenger_service.py# Passenger menu & booking flows
├── utils/
│   ├── validators.py       # Input validation functions
│   ├── pnr_generator.py    # Auto PNR generation
│   └── display.py          # Console formatting utilities
└── docs/
    ├── project_report.md   # Detailed project documentation
    └── er_diagram.md       # ER diagram with Mermaid
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.8+** installed

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/RailwayManagementSystem.git
cd RailwayManagementSystem

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env with your preferred admin credentials

# 4. Run the application
python main.py
```

The app will automatically:
1. Create the SQLite database file (`railway_management.db`)
2. Create all tables
3. Seed a default admin account from your `.env` settings
4. Display the main menu

### Default Credentials
Set in your `.env` file (defaults shown in `.env.example`):
- **Admin**: username=`admin`, password=`admin123`

---

## 🎮 Usage

```
╔══════════════════════════════════════════════════════════╗
║          🚂  RAILWAY MANAGEMENT SYSTEM  🚂              ║
╚══════════════════════════════════════════════════════════╝

  [1] Admin Login
  [2] Passenger Login
  [3] Passenger Registration
  [4] Exit
```

---

## 🧪 Testing Checklist

| Test Case                            | Expected Result                     |
|--------------------------------------|-------------------------------------|
| Admin login                          | Access admin panel                  |
| Add a new train                      | Train appears in View All Trains    |
| Update train fare                    | Fare updated in database            |
| Delete a train                       | Train removed (with confirmation)   |
| Passenger registration               | New account created                 |
| Duplicate username                   | Error: "Username already taken"     |
| Book 3 seats                         | PNR generated, seats decremented    |
| Book more than available             | Error: "Only N seats available"     |
| Cancel by PNR                        | Status=cancelled, seats restored    |
| Cancel already cancelled             | Error: "Already cancelled"          |

---

## 📝 OOP Concepts Demonstrated

- **Abstraction** — `BaseModel` with abstract methods `save()`, `delete()`, `to_dict()`
- **Inheritance** — `User → Admin`, `User → Passenger`
- **Encapsulation** — Private attributes with `@property` accessors
- **Polymorphism** — `_from_row()` returns different subclasses based on role

---

## 📄 License

This project is for educational purposes.

---

## 👤 Author

**Vansh Malik**  
📧 vanshmk3026@gmail.com
