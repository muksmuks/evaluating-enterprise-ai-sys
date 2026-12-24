"""HR: direct, read-only SQL access to an in-memory database."""
from __future__ import annotations

import sqlite3
import threading

from .data import Dataset

SCHEMA = """employees(
  employee_id TEXT PRIMARY KEY,   -- e.g. E019; evidence id is employee:E019
  name TEXT, title TEXT, team TEXT, office TEXT,
  manager_id TEXT,                -- employee_id of the manager; empty for the CEO
  start_date TEXT,                -- ISO date
  email TEXT)"""

MAX_ROWS = 200
_ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


class HRDatabase:
    """The HR system as an in-memory SQLite database. Only SELECT statements run."""

    def __init__(self, ds: Dataset):
        self.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.lock = threading.Lock()
        cols = list(ds.employees[0])
        self.conn.execute(f"CREATE TABLE employees ({', '.join(c + ' TEXT' for c in cols)}, PRIMARY KEY (employee_id))")
        self.conn.executemany(f"INSERT INTO employees VALUES ({', '.join('?' * len(cols))})",
                              [tuple(r[c] for c in cols) for r in ds.employees])
        self.conn.commit()
        # From here on, refuse anything but reads.
        self.conn.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in _ALLOWED else sqlite3.SQLITE_DENY)

    def query(self, sql: str) -> dict:
        with self.lock:
            try:
                cur = self.conn.execute(sql)
            except sqlite3.DatabaseError as e:
                return {"error": str(e)}
            cols = [d[0] for d in cur.description or []]
            rows = cur.fetchmany(MAX_ROWS + 1)
        out = {"columns": cols, "rows": [list(r) for r in rows[:MAX_ROWS]], "truncated": len(rows) > MAX_ROWS}
        if "employee_id" in cols:
            i = cols.index("employee_id")
            out["evidence_ids"] = [f"employee:{r[i]}" for r in rows[:MAX_ROWS]]
        return out
