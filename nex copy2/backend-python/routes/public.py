from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Route, Schedule, Driver, Bus
from schemas import RouteResponse, ScheduleDetailResponse, DriverResponse, PredictionResponse
from services.search import smart_search
from services.prediction import get_arrival_prediction

router = APIRouter()


@router.get("/routes", response_model=list[RouteResponse])
async def get_routes(db: Session = Depends(get_db)):
    """Get all routes"""
    routes = db.query(Route).order_by(Route.name).all()
    return routes


@router.get("/schedules", response_model=list[ScheduleDetailResponse])
async def get_schedules(route_id: int = Query(None), db: Session = Depends(get_db)):
    """Get schedules, optionally filtered by route ID"""
    query = db.query(Schedule).join(Route).join(Bus).join(Driver)
    
    if route_id:
        query = query.filter(Schedule.route_id == route_id)
    
    schedules = query.order_by(Schedule.day_of_week, Schedule.departure_time).all()
    
    result = []
    for s in schedules:
        result.append({
            "id": s.id,
            "route_id": s.route_id,
            "bus_id": s.bus_id,
            "driver_id": s.driver_id,
            "day_of_week": s.day_of_week,
            "departure_time": s.departure_time.isoformat() if s.departure_time else None,
            "arrival_time": s.arrival_time.isoformat() if s.arrival_time else None,
            "effective_from": s.effective_from.isoformat() if s.effective_from else None,
            "effective_to": s.effective_to.isoformat() if s.effective_to else None,
            "route_name": s.route.name,
            "origin": s.route.origin,
            "destination": s.route.destination,
            "bus_code": s.bus.code,
            "plate_number": s.bus.plate_number,
            "driver_name": s.driver.full_name,
            "phone": s.driver.phone,
            "created_at": s.created_at,
            "updated_at": s.updated_at,
        })
    
    return result


@router.get("/drivers/{driver_id}", response_model=DriverResponse)
async def get_driver(driver_id: int, db: Session = Depends(get_db)):
    """Get driver by ID"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    return driver


@router.get("/search")
async def search(q: str = Query(...), db: Session = Depends(get_db)):
    """Smart search across schedules, routes, buses, and drivers"""
    if not q:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query required"
        )
    results = await smart_search(q, db)
    return results


@router.get("/predictions/arrival", response_model=PredictionResponse)
async def get_prediction(schedule_id: int = Query(...), db: Session = Depends(get_db)):
    """Get arrival prediction for a schedule"""
    try:
        prediction = await get_arrival_prediction(schedule_id, db)
        return prediction
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
