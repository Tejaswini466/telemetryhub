import json
from datetime import datetime, timezone
from pathlib import Path

REJECTION_FILE = Path("data/rejected_records.jsonl")

def save_rejection(topic: str, reason: str, raw_payload: str):
    REJECTION_FILE.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "topic": topic,
        "reason": reason,
        "raw_payload": raw_payload,
        "rejected_at": datetime.now(timezone.utc).isoformat()
    }

    with REJECTION_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")
