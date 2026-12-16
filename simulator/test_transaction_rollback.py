import sqlite3
from datetime import datetime, timezone
from uuid import uuid4
from ingestion.telemetry_processor import process_telemetry, DB_FILE

tenant_id = "tenant_rollback_test"
device_id = f"device_{uuid4().hex[:8]}"
timestamp = datetime.now(timezone.utc).isoformat()

test_data = {
    "tenant_id": tenant_id,
    "device_id": device_id,
    "timestamp": timestamp,
    "temperature": 25.5,
    "voltage": 230
}

# Initialize the database tables.
setup_data = {
    **test_data,
    "device_id": f"setup_{uuid4().hex[:8]}"
}
process_telemetry(setup_data)

# Force every clean telemetry insert to fail.
with sqlite3.connect(DB_FILE) as connection:
    connection.execute("""
        CREATE TRIGGER IF NOT EXISTS simulate_storage_failure
        BEFORE INSERT ON clean_telemetry
        BEGIN
            SELECT RAISE(ABORT, 'Simulated storage failure');
        END;
    """)

try:
    try:
        process_telemetry(test_data)
        raise AssertionError("Expected storage failure did not occur")
    except sqlite3.IntegrityError as error:
        print(f"Expected failure received: {error}")

    # Verify that the transaction rolled back.
    with sqlite3.connect(DB_FILE) as connection:
        processed_count = connection.execute("""
            SELECT COUNT(*) FROM processed_events
            WHERE tenant_id = ? AND device_id = ?
              AND event_timestamp = ?
        """, (tenant_id, device_id, timestamp)).fetchone()[0]

        watermark_count = connection.execute("""
            SELECT COUNT(*) FROM device_watermarks
            WHERE tenant_id = ? AND device_id = ?
        """, (tenant_id, device_id)).fetchone()[0]

    assert processed_count == 0, "Processed event was not rolled back"
    assert watermark_count == 0, "Watermark was not rolled back"

    print("PASS: Processed event was rolled back.")
    print("PASS: Device watermark was rolled back.")
    print("\nAll transaction rollback tests passed!")

finally:
    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            DROP TRIGGER IF EXISTS simulate_storage_failure
        """)
