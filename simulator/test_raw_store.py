import sqlite3
from ingestion.telemetry_processor import DB_FILE

with sqlite3.connect(DB_FILE) as conn:
    count = conn.execute(
        "SELECT COUNT(*) FROM raw_telemetry"
    ).fetchone()[0]

print("Raw telemetry records:", count)
assert count > 0

print("PASS: Raw telemetry storage working!")