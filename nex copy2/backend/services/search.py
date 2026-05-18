"""
Smart search service for searching across routes, buses, drivers, and schedules
"""
from database import get, all
from typing import List, Dict, Optional


def smart_search(query: str) -> Dict:
    """
    Smart search across routes, buses, drivers, and schedules
    
    Args:
        query: Search query string
        
    Returns:
        Dictionary with search results
    """
    
    if not query or len(query.strip()) == 0:
        return {"schedules": [], "routes": [], "buses": [], "drivers": []}
    
    search_term = f"%{query}%"
    results = {
        "schedules": [],
        "routes": [],
        "buses": [],
        "drivers": []
    }
    
    # Search in routes
    try:
        routes = all(
            '''SELECT * FROM routes 
               WHERE name LIKE ? OR origin LIKE ? OR destination LIKE ?
               LIMIT 20''',
            [search_term, search_term, search_term]
        )
        results["routes"] = routes if routes else []
    except Exception as e:
        print(f"Error searching routes: {e}")
    
    # Search in buses
    try:
        buses = all(
            '''SELECT * FROM buses 
               WHERE code LIKE ? OR plateNumber LIKE ?
               LIMIT 20''',
            [search_term, search_term]
        )
        results["buses"] = buses if buses else []
    except Exception as e:
        print(f"Error searching buses: {e}")
    
    # Search in drivers
    try:
        drivers = all(
            '''SELECT * FROM drivers 
               WHERE fullName LIKE ? OR phone LIKE ?
               LIMIT 20''',
            [search_term, search_term]
        )
        results["drivers"] = drivers if drivers else []
    except Exception as e:
        print(f"Error searching drivers: {e}")
    
    # Search in schedules with joins
    try:
        schedules = all(
            '''SELECT s.*, r.name as routeName, r.origin, r.destination, 
                     b.code as busCode, b.plateNumber,
                     d.fullName as driverName, d.phone
              FROM schedules s
              JOIN routes r ON s.routeId = r.id
              JOIN buses b ON s.busId = b.id
              JOIN drivers d ON s.driverId = d.id
              WHERE r.name LIKE ? OR r.origin LIKE ? OR r.destination LIKE ?
                 OR b.code LIKE ? OR b.plateNumber LIKE ?
                 OR d.fullName LIKE ? OR d.phone LIKE ?
              LIMIT 50''',
            [search_term, search_term, search_term, search_term, search_term, search_term, search_term]
        )
        results["schedules"] = schedules if schedules else []
    except Exception as e:
        print(f"Error searching schedules: {e}")
    
    return results


def search_by_route(route_name: str) -> List[Dict]:
    """Search schedules by route name"""
    try:
        schedules = all(
            '''SELECT s.*, r.name as routeName, r.origin, r.destination,
                     b.code as busCode, d.fullName as driverName
              FROM schedules s
              JOIN routes r ON s.routeId = r.id
              JOIN buses b ON s.busId = b.id
              JOIN drivers d ON s.driverId = d.id
              WHERE r.name LIKE ?
              ORDER BY s.departureTime ASC
              LIMIT 50''',
            [f"%{route_name}%"]
        )
        return schedules if schedules else []
    except Exception as e:
        print(f"Error searching by route: {e}")
        return []


def search_by_day(day: str) -> List[Dict]:
    """Search schedules by day of week"""
    valid_days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
    if day not in valid_days:
        return []
    
    try:
        schedules = all(
            '''SELECT s.*, r.name as routeName, r.origin, r.destination,
                     b.code as busCode, d.fullName as driverName
              FROM schedules s
              JOIN routes r ON s.routeId = r.id
              JOIN buses b ON s.busId = b.id
              JOIN drivers d ON s.driverId = d.id
              WHERE s.dayOfWeek = ?
              ORDER BY s.departureTime ASC''',
            [day]
        )
        return schedules if schedules else []
    except Exception as e:
        print(f"Error searching by day: {e}")
        return []


def search_available_buses() -> List[Dict]:
    """Get all available active buses"""
    try:
        buses = all(
            '''SELECT * FROM buses 
               WHERE status = 'active'
               ORDER BY code ASC'''
        )
        return buses if buses else []
    except Exception as e:
        print(f"Error searching available buses: {e}")
        return []
