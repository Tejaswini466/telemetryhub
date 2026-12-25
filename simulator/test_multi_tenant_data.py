import sqlite3
from datetime import datetime, timezone
from ingestion.telemetry_processor import (
    DB_FILE,
    get_telemetry_for_tenant
)

now = datetime.now(timezone.utc).isoformat()

with sqlite3.connect(DB_FILE) as connection:
    for tenant in ("tenant_001", "tenant_002"):
        connection.execute("""
            INSERT INTO clean_telemetry (
                tenant_id, device_id, event_timestamp,
                temperature, voltage, ingested_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            tenant, "device_001", now, 25.0, 230.0, now
        ))

records_a = get_telemetry_for_tenant("tenant_001")
records_b = get_telemetry_for_tenant("tenant_002")

assert len(records_a) >= 1
assert len(records_b) >= 1
assert records_a[0]["tenant_id"] == "tenant_001"
assert records_b[0]["tenant_id"] == "tenant_002"

print("PASS: Both tenants have isolated records!")
print("Database:", DB_FILE.resolve())
print("Tenant A records:", len(records_a))
print("Tenant B records:", len(records_b))