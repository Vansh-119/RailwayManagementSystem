"""
Admin Service
-------------
Console menu and handlers for admin operations:
  • Add / Update / Delete / View trains
"""


from models.train import Train
from utils.display import (
    print_menu, print_table, print_header, print_sub_header,
    print_success, print_error, print_info, confirm,
)
from utils.validators import (
    get_validated_input, validate_non_empty, validate_positive_int,
    validate_time, validate_fare,
)


# ── Train columns for display ────────────────────────────────────────
TRAIN_DISPLAY_COLS = [
    "train_id", "train_number", "train_name", "source", "destination",
    "departure_time", "arrival_time", "total_seats", "available_seats",
    "fare", "train_status",
]


def admin_menu(admin):
    """Main menu loop for an authenticated admin."""
    while True:
        print_menu(f"Admin Panel — {admin.full_name}", [
            "Add Train",
            "Update Train",
            "Delete Train",
            "View All Trains",
            "Logout",
        ])
        choice = input("  Enter choice: ").strip()

        if choice == "1":
            _add_train(admin)
        elif choice == "2":
            _update_train(admin)
        elif choice == "3":
            _delete_train(admin)
        elif choice == "4":
            _view_all_trains()
        elif choice == "5":
            print_info("Logged out from admin panel.")
            break
        else:
            print_error("Invalid choice. Please try again.")


# ── Add Train ─────────────────────────────────────────────────────────

def _add_train(admin):
    """Prompt admin for train details and save."""
    print_sub_header("Add New Train")

    train_number = get_validated_input(
        "  Train number (e.g. 12345): ", validate_non_empty,
        "Train number cannot be empty.",
    )

    # Check for duplicate train number
    if Train.get_by_number(train_number):
        print_error(f"Train number '{train_number}' already exists.")
        return

    train_name = get_validated_input(
        "  Train name: ", validate_non_empty, "Name cannot be empty.",
    )
    source = get_validated_input(
        "  Source station: ", validate_non_empty, "Source cannot be empty.",
    )
    destination = get_validated_input(
        "  Destination station: ", validate_non_empty,
        "Destination cannot be empty.",
    )
    departure = get_validated_input(
        "  Departure time (HH:MM): ", validate_time,
        "Enter time in HH:MM format.",
    )
    arrival = get_validated_input(
        "  Arrival time (HH:MM): ", validate_time,
        "Enter time in HH:MM format.",
    )
    total_seats = int(get_validated_input(
        "  Total seats: ", validate_positive_int,
        "Must be a positive integer.",
    ))
    fare = float(get_validated_input(
        "  Fare per seat (₹): ", validate_fare,
        "Must be a positive number.",
    ))

    try:
        train = Train(
            train_number=train_number,
            train_name=train_name,
            source=source,
            destination=destination,
            departure_time=departure,
            arrival_time=arrival,
            total_seats=total_seats,
            available_seats=total_seats,
            fare=fare,
        )
        admin.add_train(train)
        print_success(f"Train '{train_name}' ({train_number}) added successfully!")
    except Exception as e:
        print_error(f"Failed to add train: {e}")


# ── Update Train ──────────────────────────────────────────────────────

def _update_train(admin):
    """Update an existing train's details."""
    print_sub_header("Update Train")
    _view_all_trains()

    train_id_str = input("  Enter Train ID to update: ").strip()
    if not validate_positive_int(train_id_str):
        print_error("Invalid Train ID.")
        return

    train = Train.get_by_id(int(train_id_str))
    if train is None:
        print_error("Train not found.")
        return

    print_info(f"Updating: {train.train_name} ({train.train_number})")
    print_info("Press Enter to keep current value.\n")

    # Each field: show current, accept new or keep
    new_name = input(f"  Train name [{train.train_name}]: ").strip()
    if new_name:
        train.train_name = new_name

    new_source = input(f"  Source [{train.source}]: ").strip()
    if new_source:
        train.source = new_source

    new_dest = input(f"  Destination [{train.destination}]: ").strip()
    if new_dest:
        train.destination = new_dest

    new_dep = input(f"  Departure time [{train.departure_time}]: ").strip()
    if new_dep:
        if validate_time(new_dep):
            train.departure_time = new_dep
        else:
            print_error("Invalid time format. Keeping old value.")

    new_arr = input(f"  Arrival time [{train.arrival_time}]: ").strip()
    if new_arr:
        if validate_time(new_arr):
            train.arrival_time = new_arr
        else:
            print_error("Invalid time format. Keeping old value.")

    new_seats = input(f"  Total seats [{train.total_seats}]: ").strip()
    if new_seats:
        if validate_positive_int(new_seats):
            old_total = train.total_seats
            new_total = int(new_seats)
            diff = new_total - old_total
            train.total_seats = new_total
            train.available_seats = max(0, train.available_seats + diff)
        else:
            print_error("Invalid number. Keeping old value.")

    new_fare = input(f"  Fare [{train.fare}]: ").strip()
    if new_fare:
        if validate_fare(new_fare):
            train.fare = float(new_fare)
        else:
            print_error("Invalid fare. Keeping old value.")

    new_status = input(f"  Status (active/cancelled) [{train.train_status}]: ").strip().lower()
    if new_status in ("active", "cancelled"):
        train.train_status = new_status
    elif new_status:
        print_error("Invalid status. Keeping old value.")

    try:
        admin.update_train(train)
        print_success("Train updated successfully!")
    except Exception as e:
        print_error(f"Failed to update train: {e}")


# ── Delete Train ──────────────────────────────────────────────────────

def _delete_train(admin):
    """Delete a train by ID (with confirmation)."""
    print_sub_header("Delete Train")
    _view_all_trains()

    train_id_str = input("  Enter Train ID to delete: ").strip()
    if not validate_positive_int(train_id_str):
        print_error("Invalid Train ID.")
        return

    train = Train.get_by_id(int(train_id_str))
    if train is None:
        print_error("Train not found.")
        return

    print_info(f"You are about to delete: {train.train_name} ({train.train_number})")
    if not confirm("  Confirm deletion? (y/n): "):
        print_info("Deletion cancelled.")
        return

    try:
        admin.delete_train(train)
        print_success("Train deleted successfully!")
    except Exception as e:
        print_error(f"Failed to delete train: {e}")


# ── View All Trains ───────────────────────────────────────────────────

def _view_all_trains():
    """Display all trains in a table."""
    trains = Train.get_all()
    print_table(trains, columns=TRAIN_DISPLAY_COLS, title="All Trains")
