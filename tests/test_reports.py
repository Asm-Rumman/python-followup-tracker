import csv
import io
from datetime import date

from followup import reports


def _setup(tracker):
    _, a = tracker.register_case("A", "Teknaf", "high", first_due=date(2027, 1, 1))
    _, b = tracker.register_case("B", "Teknaf", "low")
    _, c = tracker.register_case("C", "Ukhia", "medium")
    tracker.complete_visit(a.id, notes="ok")
    tracker.miss_visit(c.id, "away")
    return a, b, c


def test_visit_lines_wording(tracker):
    tracker.register_case("Late", "Teknaf", "high", first_due=date(2027, 1, 8))
    tracker.register_case("Now", "Teknaf", "high")
    tracker.register_case("Later", "Teknaf", "high", first_due=date(2027, 1, 13))
    lines = reports.visit_lines(tracker, tracker.storage.list_visits())
    assert "2 day(s) late" in lines[0]
    assert "due today" in lines[1]
    assert "in 3 day(s)" in lines[2]


def test_village_summary_counts(tracker):
    _setup(tracker)
    s = reports.village_summary(tracker)
    assert s["Teknaf"] == {"cases": 2, "planned": 2, "done": 1, "missed": 0, "overdue": 0}
    assert s["Ukhia"]["missed"] == 1 and s["Ukhia"]["planned"] == 1


def test_completion_rate(tracker):
    assert reports.completion_rate(tracker) == 0.0
    _setup(tracker)
    assert reports.completion_rate(tracker) == 50.0


def test_summary_text_empty_and_filled(tracker):
    assert reports.summary_text(tracker) == "No active cases yet."
    _setup(tracker)
    text = reports.summary_text(tracker)
    assert "Teknaf" in text and "Completion rate: 50.0%" in text


def test_closed_cases_leave_summary(tracker):
    case, _ = tracker.register_case("Z", "Maheshkhali", "low")
    tracker.close_case(case.id)
    assert "Maheshkhali" not in reports.village_summary(tracker)


def test_csv_export_is_parseable(tracker):
    _setup(tracker)
    rows = list(csv.DictReader(io.StringIO(reports.visits_csv(tracker))))
    assert rows[0]["case"] == "A" and rows[0]["status"] == "done"
    assert {r["status"] for r in rows} == {"done", "planned", "missed"}
