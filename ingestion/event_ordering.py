import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path

DB_FILE = Path("data/telemetry_state.db")
LATE_THRESHOLD = timedelta(minutes=5)

def classify_event(tenant_id: str, device_id: str, timestamp: str) -> str:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    event_time = datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )
    if event_time.tzinfo is None:
        event_time = event_time.replace(tzinfo=timezone.utc)

    event_time = event_time.astimezone(timezone.utc)
    event_timestamp = event_time.isoformat()

    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS device_watermarks (
                tenant_id TEXT NOT NULL,
                device_id TEXT NOT NULL,
                latest_timestamp TEXT NOT NULL,
                PRIMARY KEY (tenant_id, device_id)
            )
        """)

        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute("""
            SELECT latest_timestamp
            FROM device_watermarks
            WHERE tenant_id = ? AND device_id = ?
        """, (tenant_id, device_id)).fetchone()

        if row is None:
            connection.execute("""
                INSERT INTO device_watermarks
                (tenant_id, device_id, latest_timestamp)
                VALUES (?, ?, ?)
            """, (tenant_id, device_id, event_timestamp))

            return "IN_ORDER"

        latest_time = datetime.fromisoformat(row[0])
        
        if event_time > latest_time:
            connection.execute("""
                UPDATE device_watermarks
                SET latest_timestamp = ?
                WHERE tenant_id = ? AND device_id = ?
            """, (event_timestamp, tenant_id, device_id))

            return "IN_ORDER"

        delay = latest_time - event_time

        if delay > LATE_THRESHOLD:
            return "LATE"

        return "OUT_OF_ORDER"
