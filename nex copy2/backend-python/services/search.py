from sqlalchemy import or_
from sqlalchemy.orm import Session
from models import Schedule, Route, Bus, Driver


async def smart_search(q: str, db: Session) -> dict:
    """Smart search across routes, buses, drivers, and schedules"""
    
    if not q:
        return {"schedules": []}
    
    search_query = f"%{q}%"
    
    # Build base query
    query = db.query(Schedule).join(Route).join(Bus).join(Driver)
    
    # Search in routes
    route_filter = or_(
        Route.name.ilike(search_query),
        Route.origin.ilike(search_query),
        Route.destination.ilike(search_query)
    )
    
    # Search in buses
    bus_filter = or_(
        Bus.code.ilike(search_query),
        Bus.plate_number.ilike(search_query)
    )
    
    # Search in drivers
    driver_filter = or_(
        Driver.full_name.ilike(search_query),
        Driver.phone.ilike(search_query)
    )
    
    # Combine filters
    schedules = query.filter(
        or_(route_filter, bus_filter, driver_filter)
    ).limit(100).all()
    
    # Format results
    results = []
    for schedule in schedules:
        results.append({
            "id": schedule.id,
            "route_id": schedule.route_id,
            "bus_id": schedule.bus_id,
            "driver_id": schedule.driver_id,
            "day_of_week": schedule.day_of_week,
            "departure_time": schedule.departure_time,
            "arrival_time": schedule.arrival_time,
            "effective_from": schedule.effective_from,
            "effective_to": schedule.effective_to,
            "route_name": schedule.route.name,
            "origin": schedule.route.origin,
            "destination": schedule.route.destination,
            "bus_code": schedule.bus.code,
            "plate_number": schedule.bus.plate_number,
            "driver_name": schedule.driver.full_name,
            "phone": schedule.driver.phone,
        })
    
    return {"schedules": results}
