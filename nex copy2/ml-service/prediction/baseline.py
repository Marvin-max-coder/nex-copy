from typing import Any


def baseline_predict(schedule_id: str) -> dict[str, Any]:
    # Placeholder baseline: the Node backend will provide scheduled times.
    # Here we return neutral placeholders to keep the endpoint stable.
    return {
        "mode": "baseline",
        "scheduleId": schedule_id,
        "predictedDepartureTime": None,
        "predictedArrivalTime": None,
        "note": "Baseline in ml-service is a placeholder; backend baseline uses stored schedules. Train and enable LSTM to return real times here.",
    }
