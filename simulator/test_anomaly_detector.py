from ingestion.anomaly_detector import AnomalyDetector

detector = AnomalyDetector()

def reading(temp, voltage):
    return {
        "tenant_id": "tenant_test",
        "device_id": "device_test",
        "temperature": temp,
        "voltage": voltage
    }

# Establish normal readings.
for _ in range(10):
    detector.detect(reading(25, 230))

# Inject a temperature spike.
result = detector.detect(reading(80, 230))

print("Spike test:", result)
assert "TEMPERATURE SPIKE" in result

# Test flatline with a fresh device.
flatline_detector = AnomalyDetector()

for _ in range(5):
    result = flatline_detector.detect({
        "tenant_id": "tenant_test",
        "device_id": "flatline_device",
        "temperature": 25,
        "voltage": 230
    })

print("Flatline test:", result)
assert "TEMPERATURE FLATLINE" in result
assert "VOLTAGE FLATLINE" in result
print("All anomaly tests passed!")


# Test gradual temperature drift with a fresh device.
drift_detector = AnomalyDetector()
drift_result = []

for temp in [20, 20.2, 20.4, 20.6, 20.8,
             21, 21.5, 22, 22.5, 23]:
    drift_result = drift_detector.detect(reading(temp, 230))

print("Drift test:", drift_result)
assert "TEMPERATURE DRIFT" in drift_result

print("All anomaly detection tests passed!")
