import json
import logging
import paho.mqtt.client as mqtt
from ingestion.validator import validate_telemetry
from ingestion.rejection_store import save_rejection
from ingestion.batch_processor import BatchProcessor
from ingestion.raw_store import save_raw_telemetry
from ingestion.metrics import record_metric

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

batch_processor = BatchProcessor(batch_size=10)
batch_processor.start_periodic_flush(interval=5)

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "telemetry/+/data"

def reject_message(topic, reason, raw_payload):
    record_metric("rejected")
    try:
        save_rejection(topic, reason, raw_payload)
        logger.warning("REJECTED: %s | Topic: %s", reason, topic)
    except OSError:
        logger.exception("Could not save rejected message")


def on_connect(client, userdata, flags, reason_code, properties):
    logger.info("Connected to MQTT broker")
    client.subscribe(MQTT_TOPIC)
    logger.info("Subscribed to: %s", MQTT_TOPIC)


def on_message(client, userdata, message):
    raw_payload = message.payload.decode("utf-8", errors="replace")
    record_metric("received")
    try:
        save_raw_telemetry(message.topic, raw_payload)
    except Exception:
        logger.exception("Could not save raw telemetry")
        return
    try:
        payload = json.loads(raw_payload)

        if not isinstance(payload, dict):
            reject_message(
                message.topic, "Payload must be a JSON object", raw_payload
            )
            return

        is_valid, reason = validate_telemetry(payload)

        if not is_valid:
            reject_message(message.topic, reason, raw_payload)
            return

        batch_processor.add(payload)
        record_metric("buffered")

        logger.info(
            "BUFFERED | Device: %s",
            payload["device_id"]
        )

    except json.JSONDecodeError:
        reject_message(message.topic, "Malformed JSON", raw_payload)

def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    batch_processor.flush()

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.on_disconnect = on_disconnect

client.connect(MQTT_BROKER, MQTT_PORT)
logger.info("MQTT ingestion service started")
client.loop_forever()
