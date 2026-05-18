from flask import Blueprint, request, jsonify
from database import get, all
import requests

public_bp = Blueprint('public', __name__)

@public_bp.route('/public/routes', methods=['GET'])
def get_routes():
    """Get all routes"""
    try:
        routes = all('SELECT * FROM routes ORDER BY name ASC')
        return jsonify(routes), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@public_bp.route('/public/schedules', methods=['GET'])
def get_schedules():
    """Get schedules with optional route filter"""
    try:
        route_id = request.args.get('routeId')
        sql = '''
            SELECT s.*, r.name as routeName, r.origin, r.destination, 
                   b.code as busCode, b.plateNumber,
                   d.fullName as driverName, d.phone
            FROM schedules s
            JOIN routes r ON s.routeId = r.id
            JOIN buses b ON s.busId = b.id
            JOIN drivers d ON s.driverId = d.id
        '''
        params = []
        
        if route_id:
            sql += ' WHERE s.routeId = ?'
            params.append(route_id)
        
        schedules = all(sql, params)
        
        # Get delay predictions
        for schedule in schedules:
            try:
                response = requests.post('http://localhost:5000/predict', json=schedule)
                if response.status_code == 200:
                    schedule['predicted_delay'] = response.json().get('prediction')
            except requests.exceptions.RequestException:
                schedule['predicted_delay'] = -1 # Indicate prediction failed

        return jsonify(schedules), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@public_bp.route('/public/drivers/<int:driver_id>', methods=['GET'])
def get_driver(driver_id):
    """Get driver by ID"""
    try:
        driver = get('SELECT * FROM drivers WHERE id = ?', [driver_id])
        if not driver:
            return jsonify({'error': 'Driver not found'}), 404
        return jsonify(driver), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@public_bp.route('/public/search', methods=['GET'])
def search():
    """Natural language search across all entities"""
    try:
        q = request.args.get('q', '').strip()
        if not q:
            return jsonify({'error': 'Search query required'}), 400
        
        search_lower = q.lower()
        
        # Search routes
        routes = all('SELECT * FROM routes LIMIT 100')
        matched_routes = [r for r in routes if search_lower in r['name'].lower() 
                         or search_lower in r['origin'].lower() 
                         or search_lower in r['destination'].lower()][:20]
        
        # Search buses
        buses = all('SELECT * FROM buses LIMIT 100')
        matched_buses = [b for b in buses if search_lower in b['code'].lower() 
                        or search_lower in b['plateNumber'].lower()][:20]
        
        # Search drivers
        drivers = all('SELECT * FROM drivers LIMIT 100')
        matched_drivers = [d for d in drivers if search_lower in d['fullName'].lower() 
                          or search_lower in d['phone']][:20]
        
        # Search schedules
        schedules = all('''
            SELECT s.*, r.name as routeName, r.origin, r.destination, 
                   b.code as busCode, b.plateNumber, d.fullName as driverName, d.phone
            FROM schedules s
            JOIN routes r ON s.routeId = r.id
            JOIN buses b ON s.busId = b.id
            JOIN drivers d ON s.driverId = d.id
            LIMIT 100
        ''')
        matched_schedules = [s for s in schedules if search_lower in s['routeName'].lower() 
                            or search_lower in s['origin'].lower() 
                            or search_lower in s['destination'].lower() 
                            or search_lower in s['busCode'].lower() 
                            or search_lower in s['plateNumber'].lower() 
                            or search_lower in s['driverName'].lower() 
                            or search_lower in s['phone']][:50]
        
        return jsonify({
            'mode': 'natural-language',
            'query': q,
            'routes': matched_routes,
            'buses': matched_buses,
            'drivers': matched_drivers,
            'schedules': matched_schedules
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@public_bp.route('/public/predictions/arrival', methods=['GET'])
def get_arrival_prediction():
    """Get arrival prediction for a schedule"""
    try:
        schedule_id = request.args.get('scheduleId')
        if not schedule_id:
            return jsonify({'error': 'scheduleId required'}), 400
        
        schedule = get('''
            SELECT s.*, r.name as routeName, b.code as busCode, d.fullName as driverName
            FROM schedules s
            JOIN routes r ON s.routeId = r.id
            JOIN buses b ON s.busId = b.id
            JOIN drivers d ON s.driverId = d.id
            WHERE s.id = ?
        ''', [schedule_id])
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        return jsonify({
            'mode': 'baseline',
            'scheduleId': str(schedule['id']),
            'predictedDepartureTime': schedule['departureTime'],
            'predictedArrivalTime': schedule['arrivalTime'],
            'route': schedule['routeName'],
            'bus': schedule['busCode'],
            'driver': schedule['driverName']
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
