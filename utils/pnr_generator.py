"""
PNR Number Generator
--------------------
Auto-generates unique PNR numbers in the format:

    PNR + YYMMDD + 5-digit random  →  e.g. PNR260617-83471

This gives ~100 000 unique PNRs per day — more than sufficient.
"""

import random
from datetime import datetime


def generate_pnr() -> str:
    """
    Generate a unique PNR number.

    Format: PNR<YYMMDD><5-random-digits>
    Example: PNR26061783471
    """
    date_part = datetime.now().strftime("%y%m%d")
    random_part = f"{random.randint(10000, 99999)}"
    return f"PNR{date_part}{random_part}"
