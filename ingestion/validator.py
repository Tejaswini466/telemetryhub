from datetime import datetime

REQUIRED_FIELDS = [
    "tenant_id",
    "device_id",
    "timestamp",
    "temperature",
    "voltage",
]

def validate_telemetry(data: dict) -> tuple[bool, str]:

    for field in REQUIRED_FIELDS:
        if field not in data:
            return False, f"Missing field: {field}"

    # Check data types
    if not isinstance(data["tenant_id"], str):
        return False, "Invalid tenant_id"

    if not isinstance(data["device_id"], str):
        return False, "Invalid device_id"

    # Check timestamp
    try:
        datetime.fromisoformat(
            data["timestamp"].replace("Z", "+00:00")
        )
    except (ValueError, AttributeError):
        return False, "Invalid timestamp"

    # Check temperature
    if not isinstance(data["temperature"], (int, float)):
        return False, "Invalid temperature"

    if not -50 <= data["temperature"] <= 150:
        return False, "Temperature out of range"

    # Check voltage
    if not isinstance(data["voltage"], (int, float)):
        return False, "Invalid voltage"

    if not 0 <= data["voltage"] <= 300:
        return False, "Voltage out of range"

    return True, "Valid telemetry"
