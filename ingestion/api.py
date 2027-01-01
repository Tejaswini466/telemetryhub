from fastapi import FastAPI, Header, HTTPException
from ingestion.auth import authenticate_tenant
from ingestion.telemetry_processor import get_telemetry_for_tenant
from ingestion.metrics import get_metrics, get_performance_metrics

app = FastAPI(title="TelemetryHub API")

@app.get("/metrics")
def metrics():
    return {
        **get_metrics(),
        **get_performance_metrics()
    }

@app.get("/telemetry")
def get_telemetry(x_api_key: str = Header(default="")):
    tenant_id = authenticate_tenant(x_api_key)

    if tenant_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )
    records = get_telemetry_for_tenant(tenant_id)

    return {
        "tenant_id": tenant_id,
        "count": len(records),
        "records": records
    }
