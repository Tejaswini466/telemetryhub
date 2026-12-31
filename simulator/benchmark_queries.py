import sqlite3
import time
from ingestion.telemetry_processor import DB_FILE

def benchmark():
    query = """
        SELECT device_id, AVG(temperature), COUNT(*)
        FROM clean_telemetry
        WHERE tenant_id = ?
          AND event_timestamp >= ?
        GROUP BY device_id
    """

    with sqlite3.connect(DB_FILE) as connection:
        start = time.perf_counter()

        connection.execute(
            query,
            ("tenant_001", "2026-01-01T00:00:00Z")
        ).fetchall()

        elapsed = time.perf_counter() - start

    print(f"Query execution time: {elapsed * 1000:.3f} ms")


if __name__ == "__main__":
    benchmark()