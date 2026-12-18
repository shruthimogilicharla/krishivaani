"""Farmer results: farmers share which seed and pesticide they used and what yield they got.

Stored in SQLite (path from env KRISHIVAANI_DB, default data/reports.db).
Entries made during demos are flagged demo=1 and always shown with a 'demo' label.
"""
from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def db_path() -> str:
    return os.environ.get("KRISHIVAANI_DB", str(ROOT / "data" / "reports.db"))


def _conn():
    con = sqlite3.connect(db_path())
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT, created REAL NOT NULL,
        state TEXT NOT NULL, crop TEXT NOT NULL, season TEXT, variety TEXT NOT NULL,
        pesticide TEXT, yield_q_acre REAL NOT NULL, rating INTEGER NOT NULL, demo INTEGER NOT NULL DEFAULT 0)""")
    return con


def add(state, crop, season, variety, pesticide, yield_q_acre, rating, demo=False) -> int:
    with _conn() as con:
        cur = con.execute(
            "INSERT INTO reports (created, state, crop, season, variety, pesticide, yield_q_acre, rating, demo) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (time.time(), state, crop, season, variety.strip(), (pesticide or "").strip(), float(yield_q_acre),
             int(rating), 1 if demo else 0))
        return cur.lastrowid


def summary(state: str, crop: str, limit: int = 8) -> dict:
    with _conn() as con:
        rows = [dict(r) for r in con.execute(
            "SELECT * FROM reports WHERE state=? AND crop=? ORDER BY created DESC", (state, crop))]
    if not rows:
        return {"count": 0, "demo_count": 0, "avg_yield": None, "avg_rating": None, "by_variety": [], "recent": []}
    by_var = {}
    for r in rows:
        by_var.setdefault(r["variety"], []).append(r)
    by_variety = sorted(({"variety": k, "reports": len(v),
                          "avg_yield": round(sum(x["yield_q_acre"] for x in v) / len(v), 1),
                          "avg_rating": round(sum(x["rating"] for x in v) / len(v), 1)} for k, v in by_var.items()),
                        key=lambda d: (-d["avg_yield"], -d["reports"]))
    return {
        "count": len(rows), "demo_count": sum(r["demo"] for r in rows),
        "avg_yield": round(sum(r["yield_q_acre"] for r in rows) / len(rows), 1),
        "avg_rating": round(sum(r["rating"] for r in rows) / len(rows), 1),
        "by_variety": by_variety,
        "recent": [{k: r[k] for k in ("variety", "pesticide", "yield_q_acre", "rating", "season", "demo")}
                   for r in rows[:limit]],
    }
