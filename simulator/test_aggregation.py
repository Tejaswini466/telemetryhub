import sqlite3
from ingestion.aggregator import run_hourly_aggregation, DB_FILE

run_hourly_aggregation()

with sqlite3.connect(DB_FILE) as connection:
    rows = connection.execute(
        "SELECT * FROM hourly_telemetry"
    ).fetchall()

print("Aggregated rows:", len(rows))
assert len(rows) > 0

print("Sample:", rows[0])
print("PASS: Hourly aggregation working!")