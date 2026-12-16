
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_FILE = Path("data/telemetry_state.db")


def is_duplicate(tenant_id: str, device_id: str, timestamp: str) -> bool:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS processed_events (
                tenant_id TEXT NOT NULL,
                device_id TEXT NOT NULL,
                event_timestamp TEXT NOT NULL,
                processed_at TEXT NOT NULL,
                PRIMARY KEY (tenant_id, device_id, event_timestamp)
            )
        """)

        cursor = connection.execute("""
            INSERT OR IGNORE INTO processed_events
            (tenant_id, device_id, event_timestamp, processed_at)
            VALUES (?, ?, ?, ?)
        """, (
            tenant_id,
            device_id,
            timestamp,
            datetime.now(timezone.utc).isoformat()
        ))

        return cursor.rowcount == 0
