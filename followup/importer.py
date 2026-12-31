"""Import cases from a CSV file with the columns name, village, priority."""
import csv
from typing import List, Tuple

from .models import ValidationError
from .service import Tracker


def import_cases(tracker: Tracker, path: str) -> Tuple[int, List[str]]:
    """Register every valid row. Returns (number imported, list of error messages)."""
    imported, errors = 0, []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = {"name", "village", "priority"} - set(reader.fieldnames or [])
        if missing:
            raise ValidationError(f"CSV is missing column(s): {', '.join(sorted(missing))}")
        for line_no, row in enumerate(reader, start=2):
            try:
                tracker.register_case(row["name"], row["village"], row["priority"])
                imported += 1
            except ValidationError as exc:
                errors.append(f"line {line_no}: {exc}")
    return imported, errors
