"""Command-line interface."""
import argparse
import os
import sys
from typing import List, Optional

from . import dates, reports
from .importer import import_cases
from .models import PRIORITY_DAYS, ValidationError
from .service import Tracker
from .storage import Storage


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="followup", description="Follow-up visit tracker")
    p.add_argument("--db", default=os.environ.get("FOLLOWUP_DB", "followup.db"),
                   help="SQLite file (default: followup.db or $FOLLOWUP_DB)")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("add-case", help="register a case and schedule its first visit")
    a.add_argument("name")
    a.add_argument("village")
    a.add_argument("--priority", default="medium", choices=list(PRIORITY_DAYS))
    a.add_argument("--first-due", help="date of the first visit (default: today)")

    l = sub.add_parser("list-cases", help="list active cases")
    l.add_argument("--village")

    c = sub.add_parser("complete", help="mark a visit done and plan the next one")
    c.add_argument("visit_id", type=int)
    c.add_argument("--on", help="date it was done (default: today)")
    c.add_argument("--notes", default="")

    m = sub.add_parser("miss", help="mark a visit missed and plan a retry")
    m.add_argument("visit_id", type=int)
    m.add_argument("--notes", default="")

    x = sub.add_parser("close", help="close a case and cancel its planned visits")
    x.add_argument("case_id", type=int)

    sub.add_parser("overdue", help="list overdue visits")
    u = sub.add_parser("upcoming", help="list visits due soon")
    u.add_argument("--days", type=int, default=7)
    sub.add_parser("summary", help="per-village summary and completion rate")
    sub.add_parser("export", help="print all visits as CSV")
    i = sub.add_parser("import", help="import cases from a CSV file")
    i.add_argument("csv_path")
    return p


def run(args: argparse.Namespace, tracker: Tracker) -> None:
    cmd = args.command
    if cmd == "add-case":
        first = dates.parse_date(args.first_due) if args.first_due else None
        case, visit = tracker.register_case(args.name, args.village, args.priority, first)
        print(f"Case {case.id} registered: {case.name} ({case.village}, {case.priority}).")
        print(f"First visit #{visit.id} planned for {visit.due.isoformat()}.")
    elif cmd == "list-cases":
        cases = tracker.storage.list_cases(village=args.village)
        if not cases:
            print("No cases found.")
        for c in cases:
            print(f"{c.id}: {c.name} - {c.village} - {c.priority}")
    elif cmd == "complete":
        on = dates.parse_date(args.on) if args.on else None
        nxt = tracker.complete_visit(args.visit_id, on, args.notes)
        print(f"Visit #{args.visit_id} marked done.")
        if nxt:
            print(f"Next visit #{nxt.id} planned for {nxt.due.isoformat()}.")
    elif cmd == "miss":
        nxt = tracker.miss_visit(args.visit_id, args.notes)
        print(f"Visit #{args.visit_id} marked missed.")
        if nxt:
            print(f"Retry visit #{nxt.id} planned for {nxt.due.isoformat()}.")
    elif cmd == "close":
        n = tracker.close_case(args.case_id)
        print(f"Case {args.case_id} closed; {n} planned visit(s) cancelled.")
    elif cmd == "overdue":
        lines = reports.visit_lines(tracker, tracker.overdue())
        print("\n".join(lines) if lines else "Nothing overdue.")
    elif cmd == "upcoming":
        lines = reports.visit_lines(tracker, tracker.upcoming(args.days))
        print("\n".join(lines) if lines else f"No visits due in the next {args.days} day(s).")
    elif cmd == "summary":
        print(reports.summary_text(tracker))
    elif cmd == "export":
        print(reports.visits_csv(tracker), end="")
    elif cmd == "import":
        count, errors = import_cases(tracker, args.csv_path)
        print(f"Imported {count} case(s).")
        for message in errors:
            print(f"Skipped {message}")


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    storage = Storage(args.db)
    try:
        run(args, Tracker(storage))
        return 0
    except (ValidationError, dates.DateError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    finally:
        storage.close()


if __name__ == "__main__":
    sys.exit(main())
