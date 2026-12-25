import hashlib
import hmac
import os

TENANT_API_KEYS = {
    "tenant_001": os.getenv("TENANT_001_API_KEY", "dev-tenant-001-key"),
    "tenant_002": os.getenv("TENANT_002_API_KEY", "dev-tenant-002-key"),
}

def authenticate_tenant(api_key: str) -> str | None:
    if not api_key:
        return None

    for tenant_id, stored_key in TENANT_API_KEYS.items():
        if hmac.compare_digest(
            hashlib.sha256(api_key.encode()).digest(),
            hashlib.sha256(stored_key.encode()).digest()
        ):
            return tenant_id

    return None
