"""Save and load study plans in their own SQLite table."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from modules import database_manager as db


def _connect():
    db.create_database()
    connection = sqlite3.connect(db.DATABASE_PATH)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS saved_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            days INTEGER NOT NULL,
            max_hours INTEGER NOT NULL,
            items TEXT NOT NULL
        )
    """)
    return connection


def save_plan(name, days, max_hours, items):
    """Save one plan and return its id."""
    if not name.strip():
        raise ValueError("Plan name cannot be empty.")
    if not items:
        raise ValueError("There is no plan to save.")

    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    with closing(_connect()) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO saved_plans (name, created_at, days, max_hours, items) "
            "VALUES (?, ?, ?, ?, ?)",
            (name.strip(), created_at, days, max_hours, json.dumps(items))
        )
        return cursor.lastrowid


def get_saved_plans():
    """Return all saved plans, newest first."""
    with closing(_connect()) as connection:
        rows = connection.execute(
            "SELECT id, name, created_at, days, max_hours, items "
            "FROM saved_plans ORDER BY id DESC"
        ).fetchall()

    return [
        {
            "id": row[0],
            "name": row[1],
            "created_at": row[2],
            "days": row[3],
            "max_hours": row[4],
            "items": json.loads(row[5])
        }
        for row in rows
    ]
