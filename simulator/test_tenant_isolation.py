from ingestion.telemetry_processor import get_telemetry_for_tenant

tenant_a_records = get_telemetry_for_tenant("tenant_001")
tenant_b_records = get_telemetry_for_tenant("tenant_002")

assert all(
    record["tenant_id"] == "tenant_001"
    for record in tenant_a_records
)
assert all(
    record["tenant_id"] == "tenant_002"
    for record in tenant_b_records
)

print("PASS: Tenant isolation test successful!")
