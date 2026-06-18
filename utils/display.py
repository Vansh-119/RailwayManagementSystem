"""
Display Utilities
-----------------
Pretty console output helpers for tables, headers, and menus.
"""


def print_header(title: str):
    """Print a decorated section header."""
    width = 60
    print("\n" + "═" * width)
    print(f"  {title}")
    print("═" * width)


def print_sub_header(title: str):
    """Print a lighter sub-header."""
    print(f"\n── {title} {'─' * (50 - len(title))}")


def print_menu(title: str, options: list):
    """
    Print a numbered menu.

    Parameters
    ----------
    title   : str          – menu heading
    options : list[str]    – list of option labels
    """
    print_header(title)
    for i, option in enumerate(options, 1):
        print(f"  [{i}] {option}")
    print()


def print_table(rows, columns=None, title=None):
    """
    Print a list of dicts (or list of model objects with to_dict())
    as an aligned ASCII table.

    Parameters
    ----------
    rows    : list[dict] | list[BaseModel]
    columns : list[str] | None – column keys to display (default: all)
    title   : str | None       – optional title above the table
    """
    if not rows:
        print("  (no records found)")
        return

    # Normalise to list of dicts
    data = []
    for r in rows:
        if isinstance(r, dict):
            data.append(r)
        elif hasattr(r, "to_dict"):
            data.append(r.to_dict())
        else:
            data.append(vars(r))

    if columns is None:
        columns = list(data[0].keys())

    # Calculate column widths
    col_widths = {}
    for col in columns:
        header_len = len(str(col))
        max_data = max((len(str(row.get(col, ""))) for row in data), default=0)
        col_widths[col] = max(header_len, max_data) + 2

    # Build separator and header
    sep = "+" + "+".join("-" * col_widths[c] for c in columns) + "+"
    header_line = "|" + "|".join(
        str(c).center(col_widths[c]) for c in columns
    ) + "|"

    if title:
        print(f"\n  {title}")
    print(sep)
    print(header_line)
    print(sep)

    # Data rows
    for row in data:
        line = "|" + "|".join(
            str(row.get(c, "")).center(col_widths[c]) for c in columns
        ) + "|"
        print(line)

    print(sep)
    print(f"  Total records: {len(data)}\n")


def print_booking_details(booking_dict: dict):
    """Print a single booking in a readable card format."""
    print("\n┌────────────────────────────────────────────┐")
    print(f"│  PNR Number   : {booking_dict.get('pnr_number', 'N/A'):<26}│")
    print(f"│  Train        : {booking_dict.get('train_number', '')} – {booking_dict.get('train_name', ''):<15}│")
    print(f"│  Route        : {booking_dict.get('source', '')} → {booking_dict.get('destination', ''):<14}│")
    print(f"│  Travel Date  : {str(booking_dict.get('travel_date', 'N/A')):<26}│")
    print(f"│  Seats        : {str(booking_dict.get('num_seats', 0)):<26}│")
    print(f"│  Total Fare   : ₹{str(booking_dict.get('total_fare', 0)):<25}│")
    print(f"│  Status       : {str(booking_dict.get('status', 'N/A')).upper():<26}│")
    print("└────────────────────────────────────────────┘")


def print_success(msg: str):
    """Print a success message."""
    print(f"\n  ✔ {msg}")


def print_error(msg: str):
    """Print an error message."""
    print(f"\n  ✗ {msg}")


def print_info(msg: str):
    """Print an info message."""
    print(f"\n  ℹ {msg}")


def confirm(prompt: str = "Are you sure? (y/n): ") -> bool:
    """Ask for yes/no confirmation."""
    return input(prompt).strip().lower() in ("y", "yes")
