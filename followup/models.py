"""Plain data classes and the follow-up rules."""
from dataclasses import dataclass
from datetime import date
from typing import Optional

# Days between visits for each priority level.
PRIORITY_DAYS = {"high": 7, "medium": 14, "low": 30}
# A missed visit is retried after this many days.
RETRY_DAYS = 3

PLANNED = "planned"
DONE = "done"
MISSED = "missed"
CANCELLED = "cancelled"
STATUSES = (PLANNED, DONE, MISSED, CANCELLED)


class ValidationError(ValueError):
    """Raised when user input breaks a rule."""


@dataclass
class Case:
    id: int
    name: str
    village: str
    priority: str
    active: bool = True


@dataclass
class Visit:
    id: int
    case_id: int
    due: date
    status: str = PLANNED
    done_on: Optional[date] = None
    notes: str = ""


def validate_case_fields(name: str, village: str, priority: str) -> tuple:
    """Return cleaned (name, village, priority) or raise ValidationError."""
    name = " ".join((name or "").split())
    village = " ".join((village or "").split())
    priority = (priority or "").strip().lower()
    if not name:
        raise ValidationError("Case name is required.")
    if not village:
        raise ValidationError("Village is required.")
    if priority not in PRIORITY_DAYS:
        raise ValidationError(
            f"Priority must be one of: {', '.join(PRIORITY_DAYS)} (got '{priority}')."
        )
    return name, village, priority
