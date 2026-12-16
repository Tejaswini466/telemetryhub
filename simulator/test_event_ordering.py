from datetime import datetime, timezone, timedelta
from uuid import uuid4
from ingestion.event_ordering import classify_event

tenant_id = "tenant_test"
device_id = f"device_order_{uuid4().hex[:8]}"
base_time = datetime.now(timezone.utc)

test_cases = [
    ("First event", base_time, "IN_ORDER"),
    ("Newer event", base_time + timedelta(minutes=2), "IN_ORDER"),
    ("One minute behind", base_time + timedelta(minutes=1), "OUT_OF_ORDER"),
    ("Six minutes behind", base_time - timedelta(minutes=4), "LATE"),
]

print("Starting event ordering tests...\n")

for description, event_time, expected in test_cases:
    timestamp = event_time.isoformat()
    result = classify_event(tenant_id, device_id, timestamp)

    status = "PASS" if result == expected else "FAIL"
    print(
        f"{status} | {description} | "
        f"Expected: {expected} | Got: {result}"
    )

    assert result == expected, f"{description} failed"

print("\nAll event ordering tests passed!")
