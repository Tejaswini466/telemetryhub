import sqlite3
from datetime import datetime, timezone
from ingestion.telemetry_processor import DB_FILE

def record_metric(metric_name):
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_metrics (
                metric_name TEXT PRIMARY KEY,
                metric_value INTEGER DEFAULT 0
            )
        """)

        conn.execute("""
            INSERT INTO ingestion_metrics (metric_name, metric_value)
            VALUES (?, 1)
            ON CONFLICT(metric_name)
            DO UPDATE SET metric_value = metric_value + 1
        """, (metric_name,))


def get_metrics():
    with sqlite3.connect(DB_FILE, timeout=10) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_metrics (
                metric_name TEXT PRIMARY KEY,
                metric_value INTEGER DEFAULT 0
            )
        """)

        rows = conn.execute(
            "SELECT metric_name, metric_value FROM ingestion_metrics"
        ).fetchall()

    metrics = dict(rows)

    received = metrics.get("received", 0)
    rejected = metrics.get("rejected", 0)

    return {
        "received": received,
        "buffered": metrics.get("buffered", 0),
        "rejected": rejected,
        "rejection_rate_percent": (
            round(rejected / received * 100, 2) if received else 0
        )
    }