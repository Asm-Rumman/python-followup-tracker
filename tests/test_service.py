from datetime import date

import pytest

from conftest import TODAY
from followup.models import ValidationError


def test_register_schedules_first_visit_today(tracker):
    case, visit = tracker.register_case("A", "Teknaf", "high")
    assert visit.due == TODAY and visit.status == "planned" and visit.case_id == case.id


def test_register_with_first_due(tracker):
    _, visit = tracker.register_case("A", "Teknaf", "low", first_due=date(2027, 2, 1))
    assert visit.due == date(2027, 2, 1)


def test_register_rejects_bad_priority(tracker):
    with pytest.raises(ValidationError):
        tracker.register_case("A", "Teknaf", "urgent")


@pytest.mark.parametrize("priority,days", [("high", 7), ("medium", 14), ("low", 30)])
def test_complete_schedules_next_by_priority(tracker, priority, days):
    _, v = tracker.register_case("A", "Teknaf", priority)
    nxt = tracker.complete_visit(v.id)
    assert (nxt.due - TODAY).days == days
    assert tracker.storage.get_visit(v.id).status == "done"


def test_complete_uses_given_date(tracker):
    _, v = tracker.register_case("A", "Teknaf", "high")
    nxt = tracker.complete_visit(v.id, done_on=date(2027, 1, 5), notes="child well")
    assert nxt.due == date(2027, 1, 12)
    assert tracker.storage.get_visit(v.id).notes == "child well"


def test_cannot_complete_twice(tracker):
    _, v = tracker.register_case("A", "Teknaf", "high")
    tracker.complete_visit(v.id)
    with pytest.raises(ValidationError):
        tracker.complete_visit(v.id)


def test_unknown_visit(tracker):
    with pytest.raises(ValidationError):
        tracker.complete_visit(42)


def test_miss_plans_retry(tracker):
    _, v = tracker.register_case("A", "Teknaf", "low")
    retry = tracker.miss_visit(v.id, "not at home")
    assert (retry.due - TODAY).days == 3
    assert tracker.storage.get_visit(v.id).status == "missed"


def test_close_cancels_planned_visits(tracker):
    case, _ = tracker.register_case("A", "Teknaf", "high")
    assert tracker.close_case(case.id) == 1
    assert tracker.storage.list_visits(status="planned") == []
    assert tracker.storage.list_cases() == []


def test_close_unknown_case(tracker):
    with pytest.raises(ValidationError):
        tracker.close_case(7)


def test_overdue_and_upcoming(tracker):
    tracker.register_case("Late", "Teknaf", "high", first_due=date(2027, 1, 1))
    tracker.register_case("Today", "Teknaf", "high", first_due=TODAY)
    tracker.register_case("Soon", "Ukhia", "low", first_due=date(2027, 1, 15))
    tracker.register_case("Far", "Ukhia", "low", first_due=date(2027, 3, 1))
    assert [tracker.storage.get_case(v.case_id).name for v in tracker.overdue()] == ["Late"]
    names = [tracker.storage.get_case(v.case_id).name for v in tracker.upcoming(7)]
    assert names == ["Today", "Soon"]


def test_upcoming_rejects_negative_days(tracker):
    with pytest.raises(ValidationError):
        tracker.upcoming(-1)
