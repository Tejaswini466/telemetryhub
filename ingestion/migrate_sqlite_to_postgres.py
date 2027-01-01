import sqlite3
from collections import defaultdict
from ingestion.telemetry_processor import DB_FILE
from ingestion.postgres_store import get_connection

MIGRATION_NAME = "sqlite_clean_telemetry_v1"

def migrate():
    with sqlite3.connect(DB_FILE) as sqlite_conn:
        rows = sqlite_conn.execute("""
            SELECT tenant_id, device_id, event_timestamp,
                   temperature, voltage
            FROM clean_telemetry
        """).fetchall()

    grouped = defaultdict(list)

    for row in rows:
        grouped[row[0]].append(row)

    with get_connection() as pg_conn:
        with pg_conn.cursor() as cursor:

            cursor.execute(
                "SELECT 1 FROM migration_history WHERE migration_name = %s",
                (MIGRATION_NAME,)
            )

            if cursor.fetchone():
                print("Migration already completed. Skipping.")
                return

            total = 0

            for tenant_id, records in grouped.items():
                cursor.execute(
                    "SELECT set_config('app.tenant_id', %s, true)",
                    (tenant_id,)
                )

                cursor.executemany("""
                    INSERT INTO clean_telemetry (
                        tenant_id, device_id, event_timestamp,
                        temperature, voltage
                    )
                    VALUES (%s, %s, %s, %s, %s)
                """, records)

                total += len(records)

            cursor.execute("""
                INSERT INTO migration_history (
                    migration_name, rows_migrated
                )
                VALUES (%s, %s)
            """, (MIGRATION_NAME, total))

    print("Migration completed!")
    print("Records migrated:", total)


if __name__ == "__main__":
    migrate()