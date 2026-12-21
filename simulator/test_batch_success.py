import sqlite3
from datetime import datetime, timezone
from uuid import uuid4
from ingestion.telemetry_processor import process_batch, DB_FILE

tenant_id = "tenant_success_test"
device_id = f"device_{uuid4().hex[:8]}"
timestamp = datetime.now(timezone.utc).isoformat()

payload = {
    "tenant_id": tenant_id,
    "device_id": device_id,
    "timestamp": timestamp,
    "temperature": 25.5,
    "voltage": 230
}

# Initialize tables using a separate device.
setup_payload = {
    **payload,
    "device_id": f"setup_{uuid4().hex[:8]}"
}
process_batch([setup_payload])

# Submit the same event twice in one batch.
results = process_batch([payload, payload])

assert len(results) == 2
assert results[0][1] == "IN_ORDER"
assert results[1][1] == "DUPLICATE"

with sqlite3.connect(DB_FILE) as connection:
    telemetry_count = connection.execute("""
        SELECT COUNT(*) FROM clean_telemetry
        WHERE tenant_id = ? AND device_id = ?
    """, (tenant_id, device_id)).fetchone()[0]

    processed_count = connection.execute("""
        SELECT COUNT(*) FROM processed_events
        WHERE tenant_id = ? AND device_id = ?
    """, (tenant_id, device_id)).fetchone()[0]

assert telemetry_count == 1
assert processed_count == 1

print("PASS: First event was stored.")
print("PASS: Duplicate event was detected.")
print("PASS: Only one telemetry record was stored.")
print("\nAll batch success tests passed!")
