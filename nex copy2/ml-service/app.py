import os
from datetime import datetime
from fastapi import FastAPI, Query
from dotenv import load_dotenv

from prediction.predictor import predict_times

load_dotenv()

app = FastAPI(title="TMS ML Service", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/predict")
def predict(schedule_id: str = Query(min_length=1), datetime_str: str | None = None):
    dt = None
    if datetime_str:
        try:
            dt = datetime_from_iso(datetime_str)
        except Exception:
            dt = None

    return predict_times(schedule_id=schedule_id, dt=dt)


def datetime_from_iso(value: str) -> datetime:
    # Accept either full ISO or a simple "YYYY-MM-DDTHH:MM"
    return datetime.fromisoformat(value.replace("Z", "+00:00"))
