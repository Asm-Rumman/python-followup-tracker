"""Date helpers. The 'today' date can be fixed with FOLLOWUP_TODAY for repeatable runs."""
import os
from datetime import date, datetime, timedelta


class DateError(ValueError):
    """Raised when a date string cannot be understood."""


def parse_date(text: str) -> date:
    """Parse YYYY-MM-DD (also accepts DD/MM/YYYY, common in Bangladesh)."""
    text = (text or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise DateError(f"Invalid date '{text}'. Use YYYY-MM-DD or DD/MM/YYYY.")


def today() -> date:
    """Return today's date, or the date in FOLLOWUP_TODAY when it is set."""
    fixed = os.environ.get("FOLLOWUP_TODAY")
    return parse_date(fixed) if fixed else date.today()


def add_days(d: date, days: int) -> date:
    return d + timedelta(days=days)
