import json
import time
from datetime import datetime, timezone, timedelta
from uuid import uuid4
import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("localhost", 1883)
client.loop_start()

tenant_id = "tenant_001"
device_id = f"device_order_{uuid4().hex[:8]}"
topic = f"telemetry/{device_id}/data"

base_time = datetime.now(timezone.utc)

events = [
    ("Newest event", base_time + timedelta(minutes=10)),
    ("Two minutes behind", base_time + timedelta(minutes=8)),
    ("Ten minutes behind", base_time),
]

print("Starting MQTT event-ordering test...", flush=True)

for description, event_time in events:
    payload = {
        "tenant_id": tenant_id,
        "device_id": device_id,
        "timestamp": event_time.isoformat(),
        "temperature": 27.5,
        "voltage": 230
    }
    info = client.publish(topic, json.dumps(payload))
    info.wait_for_publish()

    print(f"Published: {description}", flush=True)
    time.sleep(1)

client.loop_stop()
client.disconnect()
print("MQTT ordering test completed.", flush=True)