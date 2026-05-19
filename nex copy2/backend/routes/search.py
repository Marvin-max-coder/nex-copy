"""
Public search routes for searching schedules, routes, buses, and drivers
"""
from flask import Blueprint, request, jsonify
from services.search import smart_search, search_by_route, search_by_day, search_available_buses

search_bp = Blueprint('search', __name__)


@search_bp.route('/search', methods=['GET'])
def search():
    """
    Smart search across all resources
    Query params: q (search query)
    """
    try:
        query = request.args.get('q', '').strip()
        
        if not query:
            return jsonify({'error': 'Search query required'}), 400
        
        if len(query) < 2:
            return jsonify({'error': 'Search query must be at least 2 characters'}), 400
        
        results = smart_search(query)
        return jsonify(results), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@search_bp.route('/search/routes', methods=['GET'])
def search_routes():
    """Search schedules by route name"""
    try:
        route_name = request.args.get('name', '').strip()
        
        if not route_name:
            return jsonify({'error': 'Route name required'}), 400
        
        results = search_by_route(route_name)
        return jsonify(results), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@search_bp.route('/search/schedules/day', methods=['GET'])
def search_schedules_by_day():
    """Search schedules by day of week"""
    try:
        day = request.args.get('day', '').strip()
        
        if not day:
            return jsonify({'error': 'Day required'}), 400
        
        valid_days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
        if day not in valid_days:
            return jsonify({'error': f'Invalid day. Must be one of: {", ".join(valid_days)}'}), 400
        
        results = search_by_day(day)
        return jsonify(results), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@search_bp.route('/search/buses/available', methods=['GET'])
def get_available_buses():
    """Get all available active buses"""
    try:
        buses = search_available_buses()
        return jsonify(buses), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
