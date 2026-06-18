"""
Railway Management System — Main Entry Point
=============================================
A console-based application with Admin and Passenger roles.

Run:
    python main.py
"""

import sys

from database.schema import initialise_database
from services.auth_service import register_passenger, login
from services.admin_service import admin_menu
from services.passenger_service import passenger_menu
from models.user import Admin, Passenger
from utils.display import print_menu, print_header, print_error, print_info


BANNER = r"""
  ╔══════════════════════════════════════════════════════════╗
  ║          🚂  RAILWAY MANAGEMENT SYSTEM  🚂              ║
  ║          ─────────────────────────────────               ║
  ║    Manage trains, book tickets & travel smart!           ║
  ╚══════════════════════════════════════════════════════════╝
"""


def main():
    """Application entry point."""
    print(BANNER)

    # Initialise DB and tables
    try:
        initialise_database()
    except SystemExit:
        sys.exit(1)
    except Exception as e:
        print(f"\n[FATAL] Database initialisation failed: {e}")
        sys.exit(1)

    # Main loop
    while True:
        print_menu("Main Menu", [
            "Admin Login",
            "Passenger Login",
            "Passenger Registration",
            "Exit",
        ])
        choice = input("  Enter choice: ").strip()

        if choice == "1":
            user = login()
            if user and isinstance(user, Admin):
                admin_menu(user)
            elif user:
                print_error("This account is not an admin. Use Passenger Login.")

        elif choice == "2":
            user = login()
            if user and isinstance(user, Passenger):
                passenger_menu(user)
            elif user:
                print_error("This account is an admin. Use Admin Login.")

        elif choice == "3":
            passenger = register_passenger()
            if passenger:
                print_info("You can now login using option [2].")

        elif choice == "4":
            print_header("Goodbye!")
            print("  Thank you for using Railway Management System.\n")
            sys.exit(0)

        else:
            print_error("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
