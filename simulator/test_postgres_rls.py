from datetime import datetime, timezone
from ingestion.postgres_store import (
    get_connection,
    get_telemetry_for_tenant
)

def insert_test_record(tenant_id):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.tenant_id', %s, true)",
                (tenant_id,)
            )

            cursor.execute("""
                INSERT INTO clean_telemetry (
                    tenant_id, device_id, event_timestamp,
                    temperature, voltage
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                tenant_id,
                "rls_test_device",
                datetime.now(timezone.utc),
                25.0,
                230.0
            ))


insert_test_record("tenant_001")
insert_test_record("tenant_002")

records_a = get_telemetry_for_tenant("tenant_001")
records_b = get_telemetry_for_tenant("tenant_002")

assert records_a, "Tenant 001 has no visible records"
assert records_b, "Tenant 002 has no visible records"

assert all(r["tenant_id"] == "tenant_001" for r in records_a)
assert all(r["tenant_id"] == "tenant_002" for r in records_b)

print("Tenant 001 records:", len(records_a))
print("Tenant 002 records:", len(records_b))
print("PASS: PostgreSQL RLS isolation successful!")