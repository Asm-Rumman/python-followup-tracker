"""Business rules: scheduling, completing, missing and closing visits."""
from datetime import date
from typing import Callable, List, Optional, Tuple

from . import dates
from .models import (CANCELLED, DONE, MISSED, PLANNED, PRIORITY_DAYS, RETRY_DAYS,
                     Case, ValidationError, Visit, validate_case_fields)
from .storage import Storage


class Tracker:
    def __init__(self, storage: Storage, today_fn: Callable[[], date] = dates.today):
        self.storage = storage
        self.today = today_fn

    def register_case(self, name: str, village: str, priority: str,
                      first_due: Optional[date] = None) -> Tuple[Case, Visit]:
        """Create a case and schedule its first visit (today unless first_due is given)."""
        name, village, priority = validate_case_fields(name, village, priority)
        case = self.storage.add_case(name, village, priority)
        visit = self.storage.add_visit(case.id, first_due or self.today())
        return case, visit

    def _open_visit(self, visit_id: int) -> Visit:
        visit = self.storage.get_visit(visit_id)
        if visit is None:
            raise ValidationError(f"Visit {visit_id} does not exist.")
        if visit.status != PLANNED:
            raise ValidationError(f"Visit {visit_id} is already {visit.status}.")
        return visit

    def complete_visit(self, visit_id: int, done_on: Optional[date] = None,
                       notes: str = "") -> Optional[Visit]:
        """Mark a visit done and schedule the next one based on the case priority."""
        visit = self._open_visit(visit_id)
        done_on = done_on or self.today()
        self.storage.update_visit(visit_id, DONE, done_on, notes)
        case = self.storage.get_case(visit.case_id)
        if not case.active:
            return None
        return self.storage.add_visit(case.id, dates.add_days(done_on, PRIORITY_DAYS[case.priority]))

    def miss_visit(self, visit_id: int, notes: str = "") -> Optional[Visit]:
        """Mark a visit missed and plan a retry in RETRY_DAYS days."""
        visit = self._open_visit(visit_id)
        self.storage.update_visit(visit_id, MISSED, None, notes)
        case = self.storage.get_case(visit.case_id)
        if not case.active:
            return None
        return self.storage.add_visit(case.id, dates.add_days(self.today(), RETRY_DAYS))

    def close_case(self, case_id: int) -> int:
        """Deactivate a case and cancel its planned visits. Returns how many were cancelled."""
        if self.storage.get_case(case_id) is None:
            raise ValidationError(f"Case {case_id} does not exist.")
        self.storage.deactivate_case(case_id)
        cancelled = 0
        for visit in self.storage.list_visits(status=PLANNED, case_id=case_id):
            self.storage.update_visit(visit.id, CANCELLED, None, visit.notes)
            cancelled += 1
        return cancelled

    def overdue(self) -> List[Visit]:
        """Planned visits whose due date is before today."""
        return [v for v in self.storage.list_visits(status=PLANNED) if v.due < self.today()]

    def upcoming(self, days: int = 7) -> List[Visit]:
        """Planned visits due from today up to and including today + days."""
        if days < 0:
            raise ValidationError("Days must be zero or more.")
        start, end = self.today(), dates.add_days(self.today(), days)
        return [v for v in self.storage.list_visits(status=PLANNED) if start <= v.due <= end]
