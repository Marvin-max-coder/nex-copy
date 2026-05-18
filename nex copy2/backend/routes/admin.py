from flask import Blueprint, request, jsonify
from database import get, all, run
from routes.auth_utils import require_auth, require_role

admin_bp = Blueprint('admin', __name__)

# ===== BUSES =====
@admin_bp.route('/admin/buses', methods=['GET'])
@require_auth
@require_role('admin')
def get_buses():
    """Get all buses"""
    try:
        buses = all('SELECT * FROM buses ORDER BY id DESC')
        return jsonify(buses), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/buses', methods=['POST'])
@require_auth
@require_role('admin')
def create_bus():
    """Create new bus"""
    try:
        data = request.get_json() or {}
        code = data.get('code')
        plate_number = data.get('plateNumber')
        capacity = data.get('capacity', 40)
        status = data.get('status', 'active')
        
        if not code or not plate_number:
            return jsonify({'error': 'code and plateNumber required'}), 400
        
        result = run(
            'INSERT INTO buses (code, plateNumber, capacity, status) VALUES (?, ?, ?, ?)',
            [code, plate_number, capacity, status]
        )
        return jsonify({
            'id': result['id'],
            'code': code,
            'plateNumber': plate_number,
            'capacity': capacity,
            'status': status
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/buses/<int:bus_id>', methods=['PUT'])
@require_auth
@require_role('admin')
def update_bus(bus_id):
    """Update bus"""
    try:
        bus = get('SELECT * FROM buses WHERE id = ?', [bus_id])
        if not bus:
            return jsonify({'error': 'Bus not found'}), 404
        
        data = request.get_json() or {}
        updates = []
        values = []
        
        if 'code' in data:
            updates.append('code = ?')
            values.append(data['code'])
        if 'plateNumber' in data:
            updates.append('plateNumber = ?')
            values.append(data['plateNumber'])
        if 'capacity' in data:
            updates.append('capacity = ?')
            values.append(data['capacity'])
        if 'status' in data:
            updates.append('status = ?')
            values.append(data['status'])
        
        if updates:
            values.append(bus_id)
            run(f"UPDATE buses SET {', '.join(updates)} WHERE id = ?", values)
        
        updated = get('SELECT * FROM buses WHERE id = ?', [bus_id])
        return jsonify(updated), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/buses/<int:bus_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_bus(bus_id):
    """Delete bus"""
    try:
        bus = get('SELECT * FROM buses WHERE id = ?', [bus_id])
        if not bus:
            return jsonify({'error': 'Bus not found'}), 404
        
        run('DELETE FROM buses WHERE id = ?', [bus_id])
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== DRIVERS =====
@admin_bp.route('/admin/drivers', methods=['GET'])
@require_auth
@require_role('admin')
def get_drivers():
    """Get all drivers"""
    try:
        drivers = all('SELECT * FROM drivers ORDER BY id DESC')
        return jsonify(drivers), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/drivers', methods=['POST'])
@require_auth
@require_role('admin')
def create_driver():
    """Create new driver"""
    try:
        data = request.get_json() or {}
        full_name = data.get('fullName')
        phone = data.get('phone')
        
        if not full_name or not phone:
            return jsonify({'error': 'fullName and phone are required'}), 400
        
        result = run(
            'INSERT INTO drivers (fullName, phone, licenseNumber, status) VALUES (?, ?, ?, ?)',
            [full_name, phone, data.get('licenseNumber'), data.get('status', 'active')]
        )
        
        return jsonify({'id': result['id'], **data}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/drivers/<int:driver_id>', methods=['PUT'])
@require_auth
@require_role('admin')
def update_driver(driver_id):
    """Update driver"""
    try:
        data = request.get_json() or {}
        run(
            'UPDATE drivers SET fullName = ?, phone = ?, licenseNumber = ?, status = ? WHERE id = ?',
            [data.get('fullName'), data.get('phone'), data.get('licenseNumber'), data.get('status'), driver_id]
        )
        updated = get('SELECT * FROM drivers WHERE id = ?', [driver_id])
        return jsonify(updated), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/drivers/<int:driver_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_driver(driver_id):
    """Delete driver"""
    try:
        run('DELETE FROM drivers WHERE id = ?', [driver_id])
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== ROUTES =====
@admin_bp.route('/admin/routes', methods=['GET'])
@require_auth
@require_role('admin')
def get_routes_admin():
    """Get all routes"""
    try:
        routes = all('SELECT * FROM routes ORDER BY id DESC')
        return jsonify(routes), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/routes', methods=['POST'])
@require_auth
@require_role('admin')
def create_route():
    """Create new route"""
    try:
        data = request.get_json() or {}
        result = run(
            'INSERT INTO routes (name, origin, destination, distanceKm) VALUES (?, ?, ?, ?)',
            [data.get('name'), data.get('origin'), data.get('destination'), data.get('distanceKm')]
        )
        return jsonify({'id': result['id'], **data}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/routes/<int:route_id>', methods=['PUT'])
@require_auth
@require_role('admin')
def update_route(route_id):
    """Update route"""
    try:
        data = request.get_json() or {}
        run(
            'UPDATE routes SET name = ?, origin = ?, destination = ?, distanceKm = ? WHERE id = ?',
            [data.get('name'), data.get('origin'), data.get('destination'), data.get('distanceKm'), route_id]
        )
        updated = get('SELECT * FROM routes WHERE id = ?', [route_id])
        return jsonify(updated), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/routes/<int:route_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_route(route_id):
    """Delete route"""
    try:
        run('DELETE FROM routes WHERE id = ?', [route_id])
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== SCHEDULES =====
@admin_bp.route('/admin/schedules', methods=['GET'])
@require_auth
@require_role('admin')
def get_schedules_admin():
    """Get all schedules"""
    try:
        schedules = all('''
            SELECT s.*, r.name as routeName, b.code as busCode, d.fullName as driverName
            FROM schedules s
            JOIN routes r ON s.routeId = r.id
            JOIN buses b ON s.busId = b.id
            JOIN drivers d ON s.driverId = d.id
            ORDER BY s.id DESC
        ''')
        return jsonify(schedules), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/schedules', methods=['POST'])
@require_auth
@require_role('admin')
def create_schedule():
    """Create new schedule"""
    try:
        data = request.get_json() or {}
        result = run(
            'INSERT INTO schedules (routeId, busId, driverId, dayOfWeek, departureTime, arrivalTime, status) VALUES (?, ?, ?, ?, ?, ?, ?)',
            [data.get('routeId'), data.get('busId'), data.get('driverId'), data.get('dayOfWeek'), data.get('departureTime'), data.get('arrivalTime'), data.get('status', 'scheduled')]
        )
        return jsonify({'id': result['id'], **data}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/schedules/<int:schedule_id>', methods=['PUT'])
@require_auth
@require_role('admin')
def update_schedule(schedule_id):
    """Update schedule"""
    try:
        data = request.get_json() or {}
        run(
            'UPDATE schedules SET routeId = ?, busId = ?, driverId = ?, dayOfWeek = ?, departureTime = ?, arrivalTime = ?, status = ? WHERE id = ?',
            [data.get('routeId'), data.get('busId'), data.get('driverId'), data.get('dayOfWeek'), data.get('departureTime'), data.get('arrivalTime'), data.get('status'), schedule_id]
        )
        updated = get('SELECT * FROM schedules WHERE id = ?', [schedule_id])
        return jsonify(updated), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/schedules/<int:schedule_id>', methods=['DELETE'])
@require_auth
@require_role('admin')
def delete_schedule(schedule_id):
    """Delete schedule"""
    try:
        run('DELETE FROM schedules WHERE id = ?', [schedule_id])
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
