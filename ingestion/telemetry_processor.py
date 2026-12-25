import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path

DB_FILE = Path("data/telemetry_state.db")
LATE_THRESHOLD = timedelta(minutes=5)

def process_telemetry(data: dict) -> str:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    event_time = datetime.fromisoformat(
        data["timestamp"].replace("Z", "+00:00")
    )
    if event_time.tzinfo is None:
        event_time = event_time.replace(tzinfo=timezone.utc)

    event_time = event_time.astimezone(timezone.utc)
    event_timestamp = event_time.isoformat()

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

        connection.execute("""
            CREATE TABLE IF NOT EXISTS device_watermarks (
                tenant_id TEXT NOT NULL,
                device_id TEXT NOT NULL,
                latest_timestamp TEXT NOT NULL,
                PRIMARY KEY (tenant_id, device_id)
            )
        """)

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

        connection.execute("BEGIN IMMEDIATE")

        # 1. Check and register the event atomically.
        cursor = connection.execute("""
            INSERT OR IGNORE INTO processed_events
            (tenant_id, device_id, event_timestamp, processed_at)
            VALUES (?, ?, ?, ?)
        """, (
            data["tenant_id"],
            data["device_id"],
            data["timestamp"],
            datetime.now(timezone.utc).isoformat()
        ))

        if cursor.rowcount == 0:
            return "DUPLICATE"

        # 2. Classify the event against the device watermark.
        row = connection.execute("""
            SELECT latest_timestamp
            FROM device_watermarks
            WHERE tenant_id = ? AND device_id = ?
        """, (
            data["tenant_id"],
            data["device_id"]
        )).fetchone()

        if row is None:
            event_status = "IN_ORDER"
            connection.execute("""
                INSERT INTO device_watermarks
                (tenant_id, device_id, latest_timestamp)
                VALUES (?, ?, ?)
            """, (
                data["tenant_id"],
                data["device_id"],
                event_timestamp
            ))

        else:
            latest_time = datetime.fromisoformat(row[0])
            if event_time > latest_time:
                event_status = "IN_ORDER"
                connection.execute("""
                    UPDATE device_watermarks
                    SET latest_timestamp = ?
                    WHERE tenant_id = ? AND device_id = ?
                """, (
                    event_timestamp,
                    data["tenant_id"],
                    data["device_id"]
                ))

            elif latest_time - event_time > LATE_THRESHOLD:
                event_status = "LATE"

            else:
                event_status = "OUT_OF_ORDER"

        # 3. Store the telemetry record.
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

        # The connection context commits everything together.
        return event_status


def process_batch(batch: list[dict]) -> list[tuple[dict, str]]:
    if not batch:
        return []

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    results = []

    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.execute("BEGIN IMMEDIATE")

        for data in batch:
            event_time = datetime.fromisoformat(
                data["timestamp"].replace("Z", "+00:00")
            )

            if event_time.tzinfo is None:
                event_time = event_time.replace(tzinfo=timezone.utc)

            event_time = event_time.astimezone(timezone.utc)
            event_timestamp = event_time.isoformat()

            cursor = connection.execute("""
                INSERT OR IGNORE INTO processed_events
                (tenant_id, device_id, event_timestamp, processed_at)
                VALUES (?, ?, ?, ?)
            """, (
                data["tenant_id"],
                data["device_id"],
                data["timestamp"],
                datetime.now(timezone.utc).isoformat()
            ))

            if cursor.rowcount == 0:
                results.append((data, "DUPLICATE"))
                continue

            row = connection.execute("""
                SELECT latest_timestamp
                FROM device_watermarks
                WHERE tenant_id = ? AND device_id = ?
            """, (
                data["tenant_id"],
                data["device_id"]
            )).fetchone()

            if row is None:
                event_status = "IN_ORDER"

                connection.execute("""
                    INSERT INTO device_watermarks
                    (tenant_id, device_id, latest_timestamp)
                    VALUES (?, ?, ?)
                """, (
                    data["tenant_id"],
                    data["device_id"],
                    event_timestamp
                ))

            else:
                latest_time = datetime.fromisoformat(row[0])

                if event_time > latest_time:
                    event_status = "IN_ORDER"

                    connection.execute("""
                        UPDATE device_watermarks
                        SET latest_timestamp = ?
                        WHERE tenant_id = ? AND device_id = ?
                    """, (
                        event_timestamp,
                        data["tenant_id"],
                        data["device_id"]
                    ))

                elif latest_time - event_time > LATE_THRESHOLD:
                    event_status = "LATE"

                else:
                    event_status = "OUT_OF_ORDER"

            connection.execute("""
                INSERT INTO clean_telemetry (
                    tenant_id, device_id, event_timestamp,
                    temperature, voltage, ingested_at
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

            results.append((data, event_status))

    return results

def get_telemetry_for_tenant(tenant_id: str) -> list[dict]:
    """Return telemetry belonging only to the requested tenant."""

    if not tenant_id:
        raise ValueError("tenant_id is required")

    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                tenant_id,
                device_id,
                event_timestamp,
                temperature,
                voltage,
                ingested_at
            FROM clean_telemetry
            WHERE tenant_id = ?
            ORDER BY event_timestamp DESC
        """, (tenant_id,)).fetchall()

        return [dict(row) for row in rows]
