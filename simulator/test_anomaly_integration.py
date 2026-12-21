from ingestion.anomaly_detector import AnomalyDetector
detector = AnomalyDetector()

# Feed normal readings first.
for _ in range(10):
    detector.detect({
        "tenant_id": "tenant_test",
        "device_id": "device_001",
        "temperature": 25,
        "voltage": 230
    })

# Inject a spike.
result = detector.detect({
    "tenant_id": "tenant_test",
    "device_id": "device_001",
    "temperature": 80,
    "voltage": 230
})

print("Injected spike result:", result)
assert "TEMPERATURE SPIKE" in result
print("PASS: Anomaly integration test successful!")