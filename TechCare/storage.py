"""SQLite persistence for diagnosis history and user feedback (standard library only)."""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime

DEFAULT_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "techcare.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS diagnoses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    device TEXT, os TEXT, details TEXT,
    symptoms TEXT NOT NULL, absent TEXT NOT NULL, red_flags TEXT NOT NULL,
    results TEXT NOT NULL,
    top_rule TEXT, top_problem TEXT, top_category TEXT, top_score INTEGER, urgency TEXT
);
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    diagnosis_id INTEGER, rule_id TEXT NOT NULL, helpful INTEGER NOT NULL, created_at TEXT NOT NULL
);
"""


class Storage:
    """Small repository class. Opens a short-lived connection per call (safe for Streamlit threads)."""

    def __init__(self, path: str | None = None):
        # TECHCARE_DB overrides the default location (read at call time so tests can redirect it)
        self.path = path or os.environ.get("TECHCARE_DB") or DEFAULT_DB
        with self._conn() as c:
            c.executescript(SCHEMA)

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def save_diagnosis(self, entry: dict) -> int:
        results = entry.get("results", [])
        top = results[0] if results else {}
        with self._conn() as c:
            cur = c.execute(
                "INSERT INTO diagnoses (created_at, device, os, details, symptoms, absent, red_flags, results,"
                " top_rule, top_problem, top_category, top_score, urgency) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (entry.get("created_at") or datetime.now().isoformat(timespec="seconds"), entry.get("device"),
                 entry.get("os"), entry.get("details", ""), json.dumps(entry.get("symptoms", [])),
                 json.dumps(entry.get("absent", [])), json.dumps(entry.get("red_flags", [])), json.dumps(results),
                 top.get("rule_id"), top.get("problem"), top.get("category"), top.get("confidence"),
                 (entry.get("urgency") or {}).get("level")))
            return cur.lastrowid

    @staticmethod
    def _row(row: sqlite3.Row) -> dict:
        d = dict(row)
        for k in ("symptoms", "absent", "red_flags", "results"):
            d[k] = json.loads(d[k])
        return d

    def get(self, diagnosis_id: int) -> dict | None:
        with self._conn() as c:
            row = c.execute("SELECT * FROM diagnoses WHERE id=?", (diagnosis_id,)).fetchone()
        return self._row(row) if row else None

    def list(self, limit: int = 100, category: str | None = None, search: str | None = None) -> list[dict]:
        sql, args = "SELECT * FROM diagnoses WHERE 1=1", []
        if category:
            sql += " AND top_category=?"
            args.append(category)
        if search:
            sql += " AND (top_problem LIKE ? OR details LIKE ? OR symptoms LIKE ?)"
            args += [f"%{search}%"] * 3
        sql += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        with self._conn() as c:
            return [self._row(r) for r in c.execute(sql, args).fetchall()]

    def delete(self, diagnosis_id: int) -> None:
        with self._conn() as c:
            c.execute("DELETE FROM diagnoses WHERE id=?", (diagnosis_id,))
            c.execute("DELETE FROM feedback WHERE diagnosis_id=?", (diagnosis_id,))

    def clear(self) -> None:
        with self._conn() as c:
            c.execute("DELETE FROM diagnoses")
            c.execute("DELETE FROM feedback")

    def add_feedback(self, diagnosis_id: int | None, rule_id: str, helpful: bool) -> None:
        with self._conn() as c:
            c.execute("DELETE FROM feedback WHERE diagnosis_id IS ? AND rule_id=?", (diagnosis_id, rule_id))
            c.execute("INSERT INTO feedback (diagnosis_id, rule_id, helpful, created_at) VALUES (?,?,?,?)",
                      (diagnosis_id, rule_id, int(helpful), datetime.now().isoformat(timespec="seconds")))

    def stats(self) -> dict:
        with self._conn() as c:
            total = c.execute("SELECT COUNT(*) FROM diagnoses").fetchone()[0]
            by_cat = {r[0]: r[1] for r in c.execute(
                "SELECT top_category, COUNT(*) FROM diagnoses WHERE top_category IS NOT NULL GROUP BY top_category ORDER BY 2 DESC")}
            top_problems = [(r[0], r[1]) for r in c.execute(
                "SELECT top_problem, COUNT(*) FROM diagnoses WHERE top_problem IS NOT NULL GROUP BY top_problem ORDER BY 2 DESC LIMIT 5")]
            by_day = {r[0]: r[1] for r in c.execute(
                "SELECT substr(created_at,1,10), COUNT(*) FROM diagnoses GROUP BY 1 ORDER BY 1")}
            by_urgency = {r[0]: r[1] for r in c.execute(
                "SELECT urgency, COUNT(*) FROM diagnoses WHERE urgency IS NOT NULL GROUP BY urgency")}
            fb_total, fb_help = c.execute("SELECT COUNT(*), COALESCE(SUM(helpful),0) FROM feedback").fetchone()
            avg = c.execute("SELECT AVG(top_score) FROM diagnoses WHERE top_score IS NOT NULL").fetchone()[0]
        return {"total": total, "by_category": by_cat, "top_problems": top_problems, "by_day": by_day,
                "by_urgency": by_urgency, "feedback_total": fb_total,
                "helpful_rate": round(100 * fb_help / fb_total) if fb_total else None,
                "avg_top_score": round(avg) if avg is not None else None}
