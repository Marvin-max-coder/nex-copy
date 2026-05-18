import requests
from sqlalchemy.orm import Session
from config import settings
from models import Schedule, Route, Bus, Driver


async def get_arrival_prediction(schedule_id: int, db: Session) -> dict:
    """Get arrival prediction for a schedule"""
    
    # Try ML service first
    if settings.ml_service_base_url:
        try:
            base_url = settings.ml_service_base_url.rstrip('/')
            response = requests.get(
                f"{base_url}/predict",
                params={
                    "schedule_id": schedule_id,
                }
            )
            if response.status_code == 200:
                data = response.json()
                # Support both camelCase from ML service and snake_case
                pred_arr = data.get('predicted_arrival_time') or data.get('predictedArrivalTime')
                pred_dep = data.get('predicted_departure_time') or data.get('predictedDepartureTime')
                if pred_arr or pred_dep:
                    return {
                        "mode": "ml",
                        "schedule_id": str(schedule_id),
                        "predicted_departure_time": pred_dep,
                        "predicted_arrival_time": pred_arr
                    }
        except Exception:
            # Fall back to baseline
            pass
    
    # Fall back to baseline prediction
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise ValueError(f"Schedule {schedule_id} not found")
    
    return {
        "mode": "baseline",
        "schedule_id": schedule.id,
        "predicted_departure_time": schedule.departure_time.isoformat() if schedule.departure_time else None,
        "predicted_arrival_time": schedule.arrival_time.isoformat() if schedule.arrival_time else None
    }
