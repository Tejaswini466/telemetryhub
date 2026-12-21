from collections import defaultdict, deque
from statistics import mean, pstdev

class AnomalyDetector:
    def __init__(self, window_size=20):
        self.history = defaultdict(
            lambda: {
                "temperature": deque(maxlen=window_size),
                "voltage": deque(maxlen=window_size)
            }
        )

    def detect(self, data):
        device_key = (data["tenant_id"], data["device_id"])
        anomalies = []

        thresholds = {
            "temperature": 0.5,
            "voltage": 10.0
        }

        for metric in ("temperature", "voltage"):
            value = float(data[metric])
            readings = self.history[device_key][metric]

            # Spike detection using previous readings.
            is_spike = False

            if metric == "temperature" and value >= 60:
              is_spike = True

            elif len(readings) >= 5:
              avg = mean(readings)
              deviation = pstdev(readings)

              if deviation == 0 and value != avg:
                is_spike = True
              elif deviation > 0 and abs(value - avg) > 3 * deviation:
                is_spike = True

            if is_spike:
                anomalies.append(f"{metric.upper()} SPIKE")
                continue

            readings.append(value)

            # Flatline detection.
            if len(readings) >= 5:
                recent = list(readings)[-5:]
                if len(set(recent)) == 1:
                    anomalies.append(f"{metric.upper()} FLATLINE")

            # Drift detection.
            if len(readings) >= 10:
                values = list(readings)
                midpoint = len(values) // 2

                first_half = mean(values[:midpoint])
                second_half = mean(values[midpoint:])

                if abs(second_half - first_half) > thresholds[metric]:
                    anomalies.append(f"{metric.upper()} DRIFT")

        return anomalies
