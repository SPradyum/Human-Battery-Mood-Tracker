import sqlite3
from pathlib import Path
from datetime import date, datetime
from typing import List

from models import Session


DB_PATH = Path("energy_tracker.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_name TEXT NOT NULL,
            category TEXT NOT NULL,
            session_date TEXT NOT NULL,   -- ISO date: YYYY-MM-DD
            start_time TEXT NOT NULL,     -- HH:MM
            end_time TEXT NOT NULL,       -- HH:MM
            duration_minutes INTEGER NOT NULL,
            energy_effect INTEGER NOT NULL,
            mood_before INTEGER NOT NULL,
            mood_after INTEGER NOT NULL,
            notes TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def insert_session(session: Session) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO sessions (
            activity_name, category, session_date,
            start_time, end_time, duration_minutes,
            energy_effect, mood_before, mood_after, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session.activity_name,
            session.category,
            session.session_date.isoformat(),
            session.start_time,
            session.end_time,
            session.duration_minutes,
            session.energy_effect,
            session.mood_before,
            session.mood_after,
            session.notes,
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def fetch_sessions_by_date(day: date) -> List[Session]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM sessions WHERE session_date = ? ORDER BY start_time",
        (day.isoformat(),),
    )
    rows = cur.fetchall()
    conn.close()

    sessions: List[Session] = []
    for r in rows:
        sessions.append(
            Session(
                id=r["id"],
                activity_name=r["activity_name"],
                category=r["category"],
                session_date=datetime.fromisoformat(r["session_date"]).date(),
                start_time=r["start_time"],
                end_time=r["end_time"],
                duration_minutes=r["duration_minutes"],
                energy_effect=r["energy_effect"],
                mood_before=r["mood_before"],
                mood_after=r["mood_after"],
                notes=r["notes"] or "",
            )
        )
    return sessions
