"""SQLite storage. All SQL lives here so the rest of the code stays simple."""
import sqlite3
from datetime import date
from typing import List, Optional

from .models import Case, Visit


def _to_date(value: Optional[str]) -> Optional[date]:
    return date.fromisoformat(value) if value else None


class Storage:
    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._create_tables()

    def _create_tables(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                village TEXT NOT NULL,
                priority TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS visits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL REFERENCES cases(id),
                due TEXT NOT NULL,
                status TEXT NOT NULL,
                done_on TEXT,
                notes TEXT NOT NULL DEFAULT ''
            );
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    # ---- cases ----
    def add_case(self, name: str, village: str, priority: str) -> Case:
        cur = self.conn.execute(
            "INSERT INTO cases (name, village, priority) VALUES (?, ?, ?)",
            (name, village, priority),
        )
        self.conn.commit()
        return self.get_case(cur.lastrowid)

    def get_case(self, case_id: int) -> Optional[Case]:
        row = self.conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        return self._case(row) if row else None

    def list_cases(self, village: Optional[str] = None, active_only: bool = True) -> List[Case]:
        sql, args = "SELECT * FROM cases WHERE 1=1", []
        if active_only:
            sql += " AND active = 1"
        if village:
            sql += " AND lower(village) = lower(?)"
            args.append(village)
        sql += " ORDER BY id"
        return [self._case(r) for r in self.conn.execute(sql, args)]

    def deactivate_case(self, case_id: int) -> None:
        self.conn.execute("UPDATE cases SET active = 0 WHERE id = ?", (case_id,))
        self.conn.commit()

    @staticmethod
    def _case(row) -> Case:
        return Case(row["id"], row["name"], row["village"], row["priority"], bool(row["active"]))

    # ---- visits ----
    def add_visit(self, case_id: int, due: date) -> Visit:
        cur = self.conn.execute(
            "INSERT INTO visits (case_id, due, status) VALUES (?, ?, 'planned')",
            (case_id, due.isoformat()),
        )
        self.conn.commit()
        return self.get_visit(cur.lastrowid)

    def get_visit(self, visit_id: int) -> Optional[Visit]:
        row = self.conn.execute("SELECT * FROM visits WHERE id = ?", (visit_id,)).fetchone()
        return self._visit(row) if row else None

    def list_visits(self, status: Optional[str] = None, case_id: Optional[int] = None) -> List[Visit]:
        sql, args = "SELECT * FROM visits WHERE 1=1", []
        if status:
            sql += " AND status = ?"
            args.append(status)
        if case_id is not None:
            sql += " AND case_id = ?"
            args.append(case_id)
        sql += " ORDER BY due, id"
        return [self._visit(r) for r in self.conn.execute(sql, args)]

    def update_visit(self, visit_id: int, status: str, done_on: Optional[date], notes: str) -> None:
        self.conn.execute(
            "UPDATE visits SET status = ?, done_on = ?, notes = ? WHERE id = ?",
            (status, done_on.isoformat() if done_on else None, notes, visit_id),
        )
        self.conn.commit()

    @staticmethod
    def _visit(row) -> Visit:
        return Visit(
            row["id"], row["case_id"], date.fromisoformat(row["due"]),
            row["status"], _to_date(row["done_on"]), row["notes"],
        )
