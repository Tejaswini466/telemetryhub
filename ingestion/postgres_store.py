import os
import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    return psycopg2.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"]
    )


def get_telemetry_for_tenant(tenant_id):
    if not tenant_id:
        raise ValueError("tenant_id is required")

    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT set_config('app.tenant_id', %s, true)",
                (tenant_id,)
            )

            cursor.execute("""
                SELECT tenant_id, device_id, event_timestamp,
                       temperature, voltage
                FROM clean_telemetry
                ORDER BY event_timestamp DESC
            """)

            return [dict(row) for row in cursor.fetchall()]