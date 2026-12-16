import json
import logging
import paho.mqtt.client as mqtt
from ingestion.validator import validate_telemetry
from ingestion.rejection_store import save_rejection
import sqlite3
from ingestion.telemetry_processor import process_telemetry

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "telemetry/+/data"

def reject_message(topic, reason, raw_payload):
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

        try:
            event_status = process_telemetry(payload)

        except sqlite3.Error:
            logger.exception(
                "PROCESSING ERROR | Device: %s",
                payload["device_id"]
            )
            return

        if event_status == "DUPLICATE":
            logger.warning(
                "DUPLICATE | Device: %s | Timestamp: %s",
                payload["device_id"],
                payload["timestamp"]
            )
            return

        if event_status == "LATE":
            logger.warning(
                "LATE EVENT | Device: %s | Timestamp: %s",
                payload["device_id"],
                payload["timestamp"]
            )

        elif event_status == "OUT_OF_ORDER":
            logger.warning(
                "OUT OF ORDER | Device: %s | Timestamp: %s",
                payload["device_id"],
                payload["timestamp"]
            )

        logger.info(
            "STORED | Device: %s | Status: %s",
            payload["device_id"],
            event_status
        )

    except json.JSONDecodeError:
        reject_message(message.topic, "Malformed JSON", raw_payload)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(MQTT_BROKER, MQTT_PORT)
logger.info("MQTT ingestion service started")
client.loop_forever()
