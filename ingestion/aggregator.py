import sqlite3
from pathlib import Path

DB_FILE = Path("data/telemetry_state.db")

def run_hourly_aggregation():
    with sqlite3.connect(DB_FILE, timeout=10) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS hourly_telemetry (
                tenant_id TEXT NOT NULL,
                device_id TEXT NOT NULL,
                hour TEXT NOT NULL,
                record_count INTEGER NOT NULL,
                avg_temperature REAL,
                min_temperature REAL,
                max_temperature REAL,
                avg_voltage REAL,
                PRIMARY KEY (tenant_id, device_id, hour)
            )
        """)

        connection.execute("""
            INSERT INTO hourly_telemetry (
                tenant_id,
                device_id,
                hour,
                record_count,
                avg_temperature,
                min_temperature,
                max_temperature,
                avg_voltage
            )
            SELECT
                tenant_id,
                device_id,
                strftime('%Y-%m-%dT%H:00:00Z', event_timestamp),
                COUNT(*),
                AVG(temperature),
                MIN(temperature),
                MAX(temperature),
                AVG(voltage)
            FROM clean_telemetry
            GROUP BY
                tenant_id,
                device_id,
                strftime('%Y-%m-%dT%H:00:00Z', event_timestamp)
            ON CONFLICT (tenant_id, device_id, hour)
            DO UPDATE SET
                record_count = excluded.record_count,
                avg_temperature = excluded.avg_temperature,
                min_temperature = excluded.min_temperature,
                max_temperature = excluded.max_temperature,
                avg_voltage = excluded.avg_voltage
        """)

        connection.commit()

    print("Hourly aggregation completed!")