import sqlite3
from ingestion.telemetry_processor import DB_FILE

with sqlite3.connect(DB_FILE) as connection:
    # Clean records must have valid tenant and device IDs
    invalid_records = connection.execute("""
        SELECT COUNT(*)
        FROM clean_telemetry
        WHERE tenant_id IS NULL
           OR device_id IS NULL
           OR temperature IS NULL
           OR voltage IS NULL
    """).fetchone()[0]

    # Aggregated values must be valid
    invalid_aggregates = connection.execute("""
        SELECT COUNT(*)
        FROM hourly_telemetry
        WHERE record_count <= 0
           OR avg_temperature IS NULL
           OR avg_voltage IS NULL
    """).fetchone()[0]

assert invalid_records == 0, "Invalid clean records found!"
assert invalid_aggregates == 0, "Invalid aggregates found!"

print("PASS: Data quality tests successful!")