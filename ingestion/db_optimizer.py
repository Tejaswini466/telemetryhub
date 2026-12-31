import sqlite3
from ingestion.telemetry_processor import DB_FILE

def optimize_database():
    with sqlite3.connect(DB_FILE) as connection:
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_clean_tenant_device_time
            ON clean_telemetry (
                tenant_id,
                device_id,
                event_timestamp
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_clean_tenant_time
            ON clean_telemetry (
                tenant_id,
                event_timestamp
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_hourly_tenant_hour
            ON hourly_telemetry (
                tenant_id,
                hour
            )
        """)

        connection.execute("ANALYZE")

    print("Database indexes created successfully!")


if __name__ == "__main__":
    optimize_database()