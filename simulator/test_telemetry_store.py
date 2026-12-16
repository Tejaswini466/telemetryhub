import sqlite3
from datetime import datetime, timezone
from uuid import uuid4
from ingestion.telemetry_store import store_telemetry, DB_FILE

device_id = f"device_store_{uuid4().hex[:8]}"
test_data = {
    "tenant_id": "tenant_test",
    "device_id": device_id,
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "temperature": 26.5,
    "voltage": 231.2
}

# Store the telemetry record.
store_telemetry(test_data)

# Read it back from SQLite.
with sqlite3.connect(DB_FILE) as connection:
    record = connection.execute("""
        SELECT tenant_id, device_id, event_timestamp,
               temperature, voltage, ingested_at
        FROM clean_telemetry
        WHERE device_id = ?
    """, (device_id,)).fetchone()

print("Stored telemetry record:")
print(record)

assert record is not None, "Record was not stored"
assert record[0] == test_data["tenant_id"]
assert record[1] == test_data["device_id"]
assert record[2] == test_data["timestamp"]
assert record[3] == test_data["temperature"]
assert record[4] == test_data["voltage"]
assert record[5] is not None

print("\nPASS: Telemetry storage test successful!")
