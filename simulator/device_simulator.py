import json
import random
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "telemetry/+/data"

FAULT_MODE = "random"  # Options: random, normal, spike, flatline, drift
drift_values = {}
flatline_values = {}


def create_telemetry(tenant_id: str, device_id: str) -> dict:
    temperature = round(random.uniform(20, 35), 2)
    voltage = round(random.uniform(220, 240), 2)

    fault = "spike"

    if fault == "random":
        fault = random.choice(
            ["normal", "normal", "spike", "flatline", "drift"]
        )

    if fault == "spike":
        temperature = 80.0

    elif fault == "flatline":
        temperature = 25.0
        voltage = 230.0

    elif fault == "drift":
        previous = drift_values.get(device_id, 25.0)
        temperature = round(previous + 0.5, 2)
        drift_values[device_id] = temperature

    return {
        "tenant_id": tenant_id,
        "device_id": device_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature": temperature,
        "voltage": voltage,
    }

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(MQTT_BROKER, MQTT_PORT)
print("Device simulator started...")

while True:
    tenant_id = "tenant_001"
    device_id = "device_001"
    telemetry = create_telemetry(tenant_id, device_id)
    topic = f"telemetry/{device_id}/data"
    client.publish(topic, json.dumps(telemetry))
    print(f"Published: {telemetry}")
    time.sleep(2)