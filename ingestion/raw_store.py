import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_FILE = Path("data/telemetry_state.db")

def save_raw_telemetry(topic: str, raw_payload: str) -> None:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS raw_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                raw_payload TEXT NOT NULL,
                received_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            INSERT INTO raw_telemetry (
                topic, raw_payload, received_at
            )
            VALUES (?, ?, ?)
        """, (
            topic,
            raw_payload,
            datetime.now(timezone.utc).isoformat()
        ))
