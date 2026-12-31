# python-followup-tracker

A command-line tool that helps a small field team keep track of **follow-up visits**. Register a case, plan its first visit, and every time a visit is done the next one is scheduled automatically based on the case priority. Overdue visits, upcoming visits and a per-village summary are one command away.

This is a learning project written for a portfolio. It uses sample names only and no real personal data.

## Problem it solves

Teams that visit households, trainees or beneficiaries repeatedly often track the next visit date in a notebook or a spreadsheet, and overdue cases get forgotten. This tool keeps the rules in one place: high-priority cases are revisited every 7 days, medium every 14, low every 30, and a missed visit is retried after 3 days.

## Features

- Register cases with a village and a priority (`high`, `medium`, `low`)
- Automatic scheduling of the next visit when a visit is completed
- Missed visits get a retry date; closing a case cancels its planned visits
- `overdue` and `upcoming` listings with "days late" wording
- Per-village summary table and completion rate
- CSV import of cases (bad rows are skipped and reported) and CSV export of all visits
- Dates accepted as `YYYY-MM-DD` or `DD/MM/YYYY`
- SQLite storage in a single file, standard library only

## Tech stack

Python 3.9+, `sqlite3`, `argparse`, `csv` (all standard library). `pytest` for tests.

## Project structure

```
python-followup-tracker/
├── followup/
│   ├── __init__.py
│   ├── __main__.py      # python -m followup
│   ├── cli.py           # argparse commands
│   ├── dates.py         # date parsing, FOLLOWUP_TODAY override
│   ├── importer.py      # CSV import of cases
│   ├── models.py        # Case, Visit, rules and validation
│   ├── reports.py       # text and CSV reports
│   ├── service.py       # scheduling rules (Tracker)
│   └── storage.py       # SQLite access
├── tests/               # 47 pytest tests
├── data/sample_cases.csv
├── docs/usage.md
├── pyproject.toml
└── requirements-dev.txt
```

## Setup

```bash
git clone https://github.com/Asm-Rumman/python-followup-tracker.git
cd python-followup-tracker
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Usage

```bash
python -m followup add-case "Household A" Teknaf --priority high
python -m followup list-cases
python -m followup complete 1 --notes "Visited, all well"
python -m followup miss 2 --notes "Nobody at home"
python -m followup overdue
python -m followup upcoming --days 14
python -m followup summary
python -m followup export > visits.csv
python -m followup import data/sample_cases.csv
python -m followup close 1
```

The database file is `followup.db` in the current folder; change it with `--db path` or the `FOLLOWUP_DB` environment variable. Set `FOLLOWUP_TODAY=2027-01-10` to run with a fixed "today".

Example output of `add-case` followed by `complete`:

```
Case 1 registered: Household A (Teknaf, high).
First visit #1 planned for 2027-01-10.
Visit #1 marked done.
Next visit #2 planned for 2027-01-17.
```

Example output of `summary` (a table with one row per village and a last line such as `Completion rate: 50.0%`).

See [docs/usage.md](docs/usage.md) for every command and the scheduling rules.

## Running the tests

```bash
python -m pytest
```

The tests use an in-memory database and a fixed date, so they give the same result every day.

## Limitations and next steps

- Single user, single file; no login and no sync between phones
- Visits are scheduled in calendar days only; there is no holiday or weekend handling
- The priority of an existing case cannot be edited yet (close it and register again)
- Ideas: edit command, reminders by SMS or email, a simple web page on top of `Tracker`

## License

MIT
