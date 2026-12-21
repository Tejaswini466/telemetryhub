import sqlite3
from datetime import datetime, timezone
from uuid import uuid4
from ingestion.telemetry_processor import process_batch, DB_FILE

tenant_id = "tenant_batch_test"
device_id = f"device_{uuid4().hex[:8]}"
now = datetime.now(timezone.utc)

batch = [
    {
        "tenant_id": tenant_id,
        "device_id": device_id,
        "timestamp": now.isoformat(),
        "temperature": 25.5,
        "voltage": 230
    },
    {
        "tenant_id": tenant_id,
        "device_id": device_id,
        "timestamp": (now.replace(microsecond=now.microsecond + 1)).isoformat(),
        "temperature": 26.0,
        "voltage": 231
    }
]

# Ensure database tables exist.
process_batch([{
    **batch[0],
    "device_id": f"setup_{uuid4().hex[:8]}"
}])

# Force clean telemetry inserts to fail.
with sqlite3.connect(DB_FILE) as connection:
    connection.execute("""
        CREATE TRIGGER simulate_batch_failure
        BEFORE INSERT ON clean_telemetry
        BEGIN
            SELECT RAISE(ABORT, 'Simulated batch failure');
        END;
    """)

try:
    try:
        process_batch(batch)
        raise AssertionError("Expected batch failure did not occur")
    except sqlite3.IntegrityError as error:
        print(f"Expected failure received: {error}")

    with sqlite3.connect(DB_FILE) as connection:
        processed_count = connection.execute("""
            SELECT COUNT(*) FROM processed_events
            WHERE tenant_id = ? AND device_id = ?
        """, (tenant_id, device_id)).fetchone()[0]

        watermark_count = connection.execute("""
            SELECT COUNT(*) FROM device_watermarks
            WHERE tenant_id = ? AND device_id = ?
        """, (tenant_id, device_id)).fetchone()[0]

        telemetry_count = connection.execute("""
            SELECT COUNT(*) FROM clean_telemetry
            WHERE tenant_id = ? AND device_id = ?
        """, (tenant_id, device_id)).fetchone()[0]

    assert processed_count == 0, "Processed events were not rolled back"
    assert watermark_count == 0, "Watermark was not rolled back"
    assert telemetry_count == 0, "Telemetry was not rolled back"

    print("PASS: Processed events rolled back.")
    print("PASS: Device watermark rolled back.")
    print("PASS: Clean telemetry rolled back.")
    print("\nAll batch rollback tests passed!")

finally:
    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            DROP TRIGGER IF EXISTS simulate_batch_failure
        """)
