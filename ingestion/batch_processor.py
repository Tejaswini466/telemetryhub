import logging
import threading
import time
from ingestion.telemetry_processor import process_batch

logger = logging.getLogger(__name__)
BATCH_SIZE = 10

class BatchProcessor:
    def __init__(self, batch_size=BATCH_SIZE):
        self.batch_size = batch_size
        self.buffer = []
        self.lock = threading.Lock()

    def add(self, payload):
        should_flush = False

        with self.lock:
            self.buffer.append(payload)
            should_flush = len(self.buffer) >= self.batch_size

        if should_flush:
            self.flush()

    def flush(self):
        with self.lock:
            if not self.buffer:
                return

            batch = self.buffer
            self.buffer = []

        try:
            results = process_batch(batch)

            for payload, status in results:
                if status == "DUPLICATE":
                    logger.warning(
                        "DUPLICATE | Device: %s",
                        payload["device_id"]
                    )
                else:
                    logger.info(
                        "BATCH PROCESSED | Device: %s | Status: %s",
                        payload["device_id"],
                        status
                    )

        except Exception:
            logger.exception("BATCH PROCESSING FAILED")

            # Restore the batch so it can be retried.
            with self.lock:
                self.buffer = batch + self.buffer

    def start_periodic_flush(self, interval=5):
        def run():
            while True:
                time.sleep(interval)
                self.flush()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
