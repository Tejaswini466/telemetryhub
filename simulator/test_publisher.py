
import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("localhost", 1883)
client.loop_start()

messages = [
    (
        "telemetry/device_999/data",
        '{"tenant_id":"tenant_001","device_id":"device_999",'
        '"timestamp":"2026-12-10T12:00:00Z",'
        '"temperature":9999,"voltage":230}'
    ),
    (
        "telemetry/device_999/data",
        '{"temperature": 25, invalid}'
    ),
]

for topic, payload in messages:
    info = client.publish(topic, payload)
    info.wait_for_publish()

client.loop_stop()
client.disconnect()

print("Test messages published.")
