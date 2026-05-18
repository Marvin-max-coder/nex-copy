from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Request
from sqlalchemy.orm import Session
from database import get_db
from models import Bus, Driver, Route, Schedule
from schemas import (
    BusResponse, BusCreate, BusUpdate,
    DriverResponse, DriverCreate, DriverUpdate,
    RouteResponse, RouteCreate, RouteUpdate,
    ScheduleResponse, ScheduleCreate, ScheduleUpdate
)
from security import verify_admin
from services.crawler import run_crawler_once, run_crawler_with_image, run_crawler_with_url
from typing import Optional

router = APIRouter()


# Dependency to check admin role
async def check_admin(authorization: str = Depends(lambda: None)) -> dict:
    from security import verify_token
    from fastapi import Header
    from typing import Optional
    token = Header(None, alias="Authorization")
    # This will be validated through FastAPI dependency
    return {}


# ===== BUSES =====
@router.get("/buses", response_model=list[BusResponse], dependencies=[Depends(verify_admin)])
async def get_buses(payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Get all buses"""
    buses = db.query(Bus).order_by(Bus.id.desc()).all()
    return buses


@router.post("/buses", response_model=BusResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_admin)])
async def create_bus(bus: BusCreate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Create a new bus"""
    if not bus.code or not bus.plate_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="code and plate_number required"
        )
    
    db_bus = Bus(**bus.model_dump())
    db.add(db_bus)
    db.commit()
    db.refresh(db_bus)
    return db_bus


@router.put("/buses/{bus_id}", response_model=BusResponse, dependencies=[Depends(verify_admin)])
async def update_bus(bus_id: int, bus: BusUpdate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Update a bus"""
    db_bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not db_bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )
    
    update_data = bus.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_bus, field, value)
    
    db.commit()
    db.refresh(db_bus)
    return db_bus


@router.delete("/buses/{bus_id}", dependencies=[Depends(verify_admin)])
async def delete_bus(bus_id: int, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Delete a bus"""
    db_bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not db_bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )
    
    db.delete(db_bus)
    db.commit()
    return {"ok": True}


# ===== DRIVERS =====
@router.get("/drivers", response_model=list[DriverResponse], dependencies=[Depends(verify_admin)])
async def get_drivers(payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Get all drivers"""
    drivers = db.query(Driver).order_by(Driver.id.desc()).all()
    return drivers


@router.post("/drivers", response_model=DriverResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_admin)])
async def create_driver(driver: DriverCreate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Create a new driver"""
    if not driver.full_name or not driver.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="full_name and phone required"
        )
    
    db_driver = Driver(**driver.model_dump())
    db.add(db_driver)
    db.commit()
    db.refresh(db_driver)
    return db_driver


@router.put("/drivers/{driver_id}", response_model=DriverResponse, dependencies=[Depends(verify_admin)])
async def update_driver(driver_id: int, driver: DriverUpdate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Update a driver"""
    db_driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not db_driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    update_data = driver.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_driver, field, value)
    
    db.commit()
    db.refresh(db_driver)
    return db_driver


@router.delete("/drivers/{driver_id}", dependencies=[Depends(verify_admin)])
async def delete_driver(driver_id: int, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Delete a driver"""
    db_driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not db_driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    db.delete(db_driver)
    db.commit()
    return {"ok": True}


# ===== ROUTES =====
@router.get("/routes", response_model=list[RouteResponse], dependencies=[Depends(verify_admin)])
async def get_routes(payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Get all routes"""
    routes = db.query(Route).order_by(Route.id.desc()).all()
    return routes


@router.post("/routes", response_model=RouteResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_admin)])
async def create_route(route: RouteCreate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Create a new route"""
    if not route.name or not route.origin or not route.destination:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="name, origin, destination required"
        )
    
    db_route = Route(**route.model_dump())
    db.add(db_route)
    db.commit()
    db.refresh(db_route)
    return db_route


@router.put("/routes/{route_id}", response_model=RouteResponse, dependencies=[Depends(verify_admin)])
async def update_route(route_id: int, route: RouteUpdate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Update a route"""
    db_route = db.query(Route).filter(Route.id == route_id).first()
    if not db_route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )
    
    update_data = route.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_route, field, value)
    
    db.commit()
    db.refresh(db_route)
    return db_route


@router.delete("/routes/{route_id}", dependencies=[Depends(verify_admin)])
async def delete_route(route_id: int, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Delete a route"""
    db_route = db.query(Route).filter(Route.id == route_id).first()
    if not db_route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )
    
    db.delete(db_route)
    db.commit()
    return {"ok": True}


# ===== SCHEDULES =====
@router.get("/schedules", response_model=list[ScheduleResponse], dependencies=[Depends(verify_admin)])
async def get_schedules(payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Get all schedules"""
    schedules = db.query(Schedule).order_by(Schedule.id.desc()).all()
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
            "created_at": s.created_at,
            "updated_at": s.updated_at,
        })
    return result


@router.post("/schedules", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_admin)])
async def create_schedule(schedule: ScheduleCreate, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Create a new schedule"""
    if not all([schedule.route_id, schedule.bus_id, schedule.driver_id, 
                schedule.day_of_week, schedule.departure_time, 
                schedule.arrival_time, schedule.effective_from]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required fields"
        )
    
    schedule_data = schedule.model_dump()
    # Convert string times/dates to proper objects
    from datetime import time, date
    if isinstance(schedule_data['departure_time'], str):
        schedule_data['departure_time'] = time.fromisoformat(schedule_data['departure_time'])
    if isinstance(schedule_data['arrival_time'], str):
        schedule_data['arrival_time'] = time.fromisoformat(schedule_data['arrival_time'])
    if isinstance(schedule_data['effective_from'], str):
        schedule_data['effective_from'] = date.fromisoformat(schedule_data['effective_from'])
    if schedule_data.get('effective_to') and isinstance(schedule_data['effective_to'], str):
        schedule_data['effective_to'] = date.fromisoformat(schedule_data['effective_to'])
    
    db_schedule = Schedule(**schedule_data)
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    
    # Convert times/dates back to strings for response
    return {
        "id": db_schedule.id,
        "route_id": db_schedule.route_id,
        "bus_id": db_schedule.bus_id,
        "driver_id": db_schedule.driver_id,
        "day_of_week": db_schedule.day_of_week,
        "departure_time": db_schedule.departure_time.isoformat() if db_schedule.departure_time else None,
        "arrival_time": db_schedule.arrival_time.isoformat() if db_schedule.arrival_time else None,
        "effective_from": db_schedule.effective_from.isoformat() if db_schedule.effective_from else None,
        "effective_to": db_schedule.effective_to.isoformat() if db_schedule.effective_to else None,
        "created_at": db_schedule.created_at,
        "updated_at": db_schedule.updated_at,
    }


@router.delete("/schedules/{schedule_id}", dependencies=[Depends(verify_admin)])
async def delete_schedule(schedule_id: int, payload: dict = Depends(verify_admin), db: Session = Depends(get_db)):
    """Delete a schedule"""
    db_schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not db_schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schedule not found"
        )
    
    db.delete(db_schedule)
    db.commit()
    return {"ok": True}


# ===== CRAWLER =====
@router.post("/crawl/run", dependencies=[Depends(verify_admin)])
async def run_crawl(
    request: Request,
    payload: dict = Depends(verify_admin),
    db: Session = Depends(get_db),
    image: Optional[UploadFile] = File(None),
    url: Optional[str] = None
):
    """Run the crawler with image upload or URL"""
    # Try parsing URL from JSON request body if not provided as parameter/form field
    if not url and request.headers.get("content-type") == "application/json":
        try:
            body = await request.json()
            if isinstance(body, dict):
                url = body.get("url")
        except Exception:
            pass
    try:
        # Handle image upload
        if image:
            image_bytes = await image.read()
            result = await run_crawler_with_image(image_bytes, db)
            return result
        
        # Handle URL request
        elif url:
            result = await run_crawler_with_url(url, db)
            return result
        
        # No image or URL provided
        else:
            return {
                "success": False,
                "rowsProcessed": 0,
                "results": {
                    "created": 0,
                    "updated": 0,
                    "errors": ["No image or URL provided"]
                },
                "message": "Please upload an image or provide a URL",
                "timestamp": str(__import__('datetime').datetime.now())
            }
    except Exception as e:
        return {
            "success": False,
            "rowsProcessed": 0,
            "results": {
                "created": 0,
                "updated": 0,
                "errors": [str(e)]
            },
            "message": f"Crawler error: {str(e)}",
            "timestamp": str(__import__('datetime').datetime.now())
        }
