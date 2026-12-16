import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_FILE = Path("data/telemetry_state.db")

def store_telemetry(data: dict) -> None:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS clean_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                device_id TEXT NOT NULL,
                event_timestamp TEXT NOT NULL,
                temperature REAL NOT NULL,
                voltage REAL NOT NULL,
                ingested_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            INSERT INTO clean_telemetry (
                tenant_id,
                device_id,
                event_timestamp,
                temperature,
                voltage,
                ingested_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["tenant_id"],
            data["device_id"],
            data["timestamp"],
            data["temperature"],
            data["voltage"],
            datetime.now(timezone.utc).isoformat()
        ))
