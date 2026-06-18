"""
Passenger Service
-----------------
Console menu and handlers for passenger operations:
  • Search trains
  • Book ticket
  • Cancel ticket (by PNR)
  • View booking history
"""

from models.train import Train
from models.booking import Booking
from utils.display import (
    print_menu, print_table, print_sub_header, print_booking_details,
    print_success, print_error, print_info, confirm,
)
from utils.validators import (
    get_validated_input, validate_positive_int, validate_future_date,
    validate_non_empty,
)


# ── Columns for display ──────────────────────────────────────────────
SEARCH_COLS = [
    "train_id", "train_number", "train_name", "source", "destination",
    "departure_time", "arrival_time", "available_seats", "fare",
]

BOOKING_COLS = [
    "pnr_number", "train_number", "train_name", "source", "destination",
    "travel_date", "num_seats", "total_fare", "status",
]


def passenger_menu(passenger):
    """Main menu loop for an authenticated passenger."""
    while True:
        print_menu(f"Passenger Panel — {passenger.full_name}", [
            "Search Trains",
            "Book Ticket",
            "Cancel Ticket",
            "View My Bookings",
            "Logout",
        ])
        choice = input("  Enter choice: ").strip()

        if choice == "1":
            _search_trains()
        elif choice == "2":
            _book_ticket(passenger)
        elif choice == "3":
            _cancel_ticket(passenger)
        elif choice == "4":
            _view_bookings(passenger)
        elif choice == "5":
            print_info("Logged out from passenger panel.")
            break
        else:
            print_error("Invalid choice. Please try again.")


# ── Search Trains ─────────────────────────────────────────────────────

def _search_trains():
    """Search trains by source and/or destination."""
    print_sub_header("Search Trains")
    print_info("Leave blank to see all active trains.\n")

    source = input("  Source station: ").strip()
    destination = input("  Destination station: ").strip()

    trains = Train.search(
        source=source or None,
        destination=destination or None,
    )

    if not trains:
        print_info("No trains found matching your criteria.")
        return

    print_table(trains, columns=SEARCH_COLS, title="Search Results")


# ── Book Ticket ───────────────────────────────────────────────────────

def _book_ticket(passenger):
    """Book seats on a train."""
    print_sub_header("Book Ticket")

    # Show available trains first
    _search_trains()

    train_id_str = get_validated_input(
        "\n  Enter Train ID to book: ", validate_positive_int,
        "Please enter a valid Train ID.",
    )
    train_id = int(train_id_str)

    # Verify train exists and is active
    train = Train.get_by_id(train_id)
    if train is None:
        print_error("Train not found.")
        return
    if train.train_status != "active":
        print_error("This train is cancelled. Cannot book.")
        return

    num_seats_str = get_validated_input(
        "  Number of seats: ", validate_positive_int,
        "Must be a positive integer.",
    )
    num_seats = int(num_seats_str)

    # Pre-check availability
    if not train.check_availability(num_seats):
        print_error(
            f"Only {train.available_seats} seat(s) available. "
            f"Cannot book {num_seats}."
        )
        return

    travel_date = get_validated_input(
        "  Travel date (YYYY-MM-DD): ", validate_future_date,
        "Enter a valid future date in YYYY-MM-DD format.",
    )

    total_fare = float(train.fare) * num_seats
    print_info(
        f"Booking Summary: {train.train_name} ({train.train_number})\n"
        f"    Route       : {train.source} → {train.destination}\n"
        f"    Seats       : {num_seats}\n"
        f"    Total Fare  : ₹{total_fare:.2f}"
    )

    if not confirm("  Confirm booking? (y/n): "):
        print_info("Booking cancelled.")
        return

    try:
        booking = passenger.book_ticket(train_id, num_seats, travel_date)
        print_success("Ticket booked successfully!")
        print(f"\n  🎫  Your PNR Number: {booking.pnr_number}")
        print(f"      Please save this for future reference.\n")
    except ValueError as e:
        print_error(str(e))
    except Exception as e:
        print_error(f"Booking failed: {e}")


# ── Cancel Ticket ─────────────────────────────────────────────────────

def _cancel_ticket(passenger):
    """Cancel a booking by PNR number."""
    print_sub_header("Cancel Ticket")

    pnr = get_validated_input(
        "  Enter PNR number: ", validate_non_empty,
        "PNR number cannot be empty.",
    )

    # Show current booking details
    booking = Booking.get_by_pnr(pnr)
    if booking is None:
        print_error(f"No booking found with PNR: {pnr}")
        return

    if booking.user_id != passenger.user_id:
        print_error("This booking does not belong to you.")
        return

    if booking.status == "cancelled":
        print_error("This booking is already cancelled.")
        return

    print_info(f"Booking to cancel:")
    print(f"    PNR         : {booking.pnr_number}")
    print(f"    Seats       : {booking.num_seats}")
    print(f"    Total Fare  : ₹{booking.total_fare:.2f}")

    if not confirm("  Confirm cancellation? (y/n): "):
        print_info("Cancellation aborted.")
        return

    try:
        passenger.cancel_ticket(pnr)
        print_success(f"Booking {pnr} cancelled. Seats have been released.")
    except ValueError as e:
        print_error(str(e))
    except Exception as e:
        print_error(f"Cancellation failed: {e}")


# ── View Bookings ─────────────────────────────────────────────────────

def _view_bookings(passenger):
    """Display all bookings for the current passenger."""
    print_sub_header("My Bookings")

    bookings = passenger.view_bookings()
    if not bookings:
        print_info("You have no bookings yet.")
        return

    print_table(bookings, columns=BOOKING_COLS, title="Your Booking History")

    # Offer detailed view
    pnr = input("  Enter PNR for detailed view (or press Enter to skip): ").strip()
    if pnr:
        for b in bookings:
            if b.get("pnr_number") == pnr:
                print_booking_details(b)
                return
        print_error("PNR not found in your bookings.")
