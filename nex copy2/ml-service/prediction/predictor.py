import os
from datetime import datetime
from typing import Any

from prediction.baseline import baseline_predict


def predict_times(schedule_id: str, dt: datetime | None) -> dict[str, Any]:
    # Baseline always works: return scheduled times unless a trained model exists.
    model_dir = os.getenv("MODEL_DIR", "./models")
    model_path = os.path.join(model_dir, "lstm_model.keras")

    if os.path.exists(model_path):
        try:
            from prediction.lstm_runtime import lstm_predict  # optional heavy deps

            return {
                "scheduleId": schedule_id,
                "datetime": dt.isoformat() if dt else None,
                "predictedDepartureTime": lstm_predict(schedule_id, dt, model_path)["predictedDepartureTime"],
                "predictedArrivalTime": lstm_predict(schedule_id, dt, model_path)["predictedArrivalTime"],
            }
        except Exception as e:
            # Fall back if TensorFlow isn't installed or model load fails
            base = baseline_predict(schedule_id)
            base["warning"] = f"LSTM unavailable, using baseline: {type(e).__name__}"
            return base

    return baseline_predict(schedule_id)
