# Usage guide

Global option: `--db PATH` (default `followup.db`, or `$FOLLOWUP_DB`).

| Command | What it does |
|---|---|
| `add-case NAME VILLAGE [--priority P] [--first-due DATE]` | Creates a case and its first visit (default today, priority medium) |
| `list-cases [--village V]` | Lists active cases |
| `complete VISIT_ID [--on DATE] [--notes T]` | Marks the visit done, plans the next one |
| `miss VISIT_ID [--notes T]` | Marks the visit missed, plans a retry in 3 days |
| `close CASE_ID` | Closes the case and cancels planned visits |
| `overdue` | Planned visits with a due date before today |
| `upcoming [--days N]` | Planned visits due within N days (default 7) |
| `summary` | Table per village and the completion rate |
| `export` | Prints all visits as CSV |
| `import FILE.csv` | Imports cases; the file needs `name,village,priority` columns |

## Scheduling rules

| Priority | Days until next visit |
|---|---|
| high | 7 |
| medium | 14 |
| low | 30 |

The next visit is counted from the date the visit was done (`--on`), not from the planned date. A missed visit is retried 3 days after today. Only visits with status `planned` can be completed or missed.

## Exit codes

`0` success, `1` a validation, date or file error (message on stderr), `2` wrong command-line arguments (argparse).
