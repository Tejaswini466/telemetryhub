from ingestion.telemetry_processor import get_telemetry_for_tenant

tenant_a = get_telemetry_for_tenant("tenant_001")
tenant_b = get_telemetry_for_tenant("tenant_002")
print("Tenant 001 records:", len(tenant_a))
print("Tenant 002 records:", len(tenant_b))

assert all(r["tenant_id"] == "tenant_001" for r in tenant_a)
assert all(r["tenant_id"] == "tenant_002" for r in tenant_b)

print("PASS: Tenant data is separated!")
