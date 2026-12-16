import json
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

print("DUPLICATE TEST SCRIPT STARTED", flush=True)
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("localhost", 1883)
client.loop_start()

# Generate one event with a unique timestamp.
event = {
    "tenant_id": "tenant_001",
    "device_id": "device_test",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "temperature": 27.5,
    "voltage": 230
}

topic = "telemetry/device_test/data"
payload = json.dumps(event)

# Publish the exact same event twice.
for attempt in range(2):
    info = client.publish(topic, payload)
    info.wait_for_publish()
    print(f"Published copy {attempt + 1}")
    time.sleep(1)

client.loop_stop()
client.disconnect()

print("Duplicate test completed.")
