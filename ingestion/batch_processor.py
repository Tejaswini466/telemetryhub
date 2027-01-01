import logging
import threading
import time
from ingestion.telemetry_processor import process_batch
from ingestion.anomaly_detector import AnomalyDetector
from ingestion.metrics import record_processing_time

logger = logging.getLogger(__name__)
BATCH_SIZE = 10

class BatchProcessor:
    def __init__(self, batch_size=BATCH_SIZE):
        self.batch_size = batch_size
        self.buffer = []
        self.lock = threading.Lock()
        self.anomaly_detector = AnomalyDetector()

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
            start_time = time.perf_counter()
            results = process_batch(batch)
            processing_time = (time.perf_counter() - start_time) * 1000
            record_processing_time(processing_time)

            logger.info(
                "BATCH PERFORMANCE | Records: %s | Processing time: %.3f ms",
                len(batch),
                processing_time
            )

            for payload, status in results:
                anomalies = self.anomaly_detector.detect(payload)
                if anomalies:
                    logger.warning(
                        "ANOMALY DETECTED | Device: %s | Types: %s",
                        payload["device_id"],
                        ", ".join(anomalies)
                )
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
