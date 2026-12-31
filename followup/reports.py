"""Text and CSV reports built from the tracker."""
import csv
import io
from collections import defaultdict
from typing import Dict, List

from .models import DONE, MISSED
from .service import Tracker


def visit_lines(tracker: Tracker, visits) -> List[str]:
    """One line per visit: id, due date, days late, case and village."""
    lines = []
    for v in visits:
        case = tracker.storage.get_case(v.case_id)
        late = (tracker.today() - v.due).days
        when = f"{late} day(s) late" if late > 0 else ("due today" if late == 0 else f"in {-late} day(s)")
        lines.append(f"#{v.id} {v.due.isoformat()} {case.name} ({case.village}, {case.priority}) - {when}")
    return lines


def village_summary(tracker: Tracker) -> Dict[str, Dict[str, int]]:
    """Counts per village: cases, planned, done, missed, overdue."""
    summary: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"cases": 0, "planned": 0, "done": 0, "missed": 0, "overdue": 0})
    for case in tracker.storage.list_cases():
        summary[case.village]["cases"] += 1
    for v in tracker.storage.list_visits():
        case = tracker.storage.get_case(v.case_id)
        if case.village not in summary:
            continue  # closed case: not part of the live summary
        row = summary[case.village]
        if v.status == "planned":
            row["planned"] += 1
            if v.due < tracker.today():
                row["overdue"] += 1
        elif v.status in (DONE, MISSED):
            row[v.status] += 1
    return dict(sorted(summary.items()))


def completion_rate(tracker: Tracker) -> float:
    """Share of finished visits (done or missed) that were actually done, 0-100."""
    visits = tracker.storage.list_visits()
    done = sum(1 for v in visits if v.status == DONE)
    missed = sum(1 for v in visits if v.status == MISSED)
    return round(100.0 * done / (done + missed), 1) if done + missed else 0.0


def summary_text(tracker: Tracker) -> str:
    rows = village_summary(tracker)
    if not rows:
        return "No active cases yet."
    out = [f"{'Village':<16}{'Cases':>6}{'Planned':>9}{'Done':>6}{'Missed':>8}{'Overdue':>9}"]
    for village, r in rows.items():
        out.append(f"{village:<16}{r['cases']:>6}{r['planned']:>9}{r['done']:>6}{r['missed']:>8}{r['overdue']:>9}")
    out.append(f"Completion rate: {completion_rate(tracker)}%")
    return "\n".join(out)


def visits_csv(tracker: Tracker) -> str:
    """All visits as CSV text, ready to open in a spreadsheet."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["visit_id", "case", "village", "priority", "due", "status", "done_on", "notes"])
    for v in tracker.storage.list_visits():
        case = tracker.storage.get_case(v.case_id)
        writer.writerow([v.id, case.name, case.village, case.priority, v.due.isoformat(),
                         v.status, v.done_on.isoformat() if v.done_on else "", v.notes])
    return buf.getvalue()
