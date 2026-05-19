"""
Enhanced crawler routes with improved text extraction and OCR support
"""
from flask import Blueprint, request, jsonify
from database import get, all, run
from routes.auth_utils import require_auth, require_role
from services.crawler_enhanced import crawl_url, extract_text_from_image
from config import logger
import re

crawler_bp_enhanced = Blueprint('crawler_enhanced', __name__)

VALID_DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']


@crawler_bp_enhanced.route('/admin/crawl/enhanced', methods=['POST'])
@require_auth
@require_role('admin')
def crawl_enhanced():
    """
    Enhanced crawler endpoint with improved text extraction
    Supports JSON input with URL
    """
    try:
        data = request.get_json() or {}
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        logger.info(f"Starting enhanced crawl for URL: {url}")
        
        # Crawl the URL
        schedules_data, errors = crawl_url(url)
        
        results = {
            'created': 0,
            'updated': 0,
            'errors': errors,
            'skipped': 0
        }
        
        # Process extracted schedules
        for schedule in schedules_data:
            try:
                route_name = schedule.get('routeName', '').strip()
                bus_code = schedule.get('busCode', '').strip()
                day_of_week = schedule.get('dayOfWeek', '').strip()
                departure_time = schedule.get('departureTime', '').strip()
                arrival_time = schedule.get('arrivalTime', '').strip()
                
                # Validate required fields
                if not all([route_name, day_of_week, departure_time, arrival_time]):
                    results['skipped'] += 1
                    continue
                
                if day_of_week not in VALID_DAYS:
                    results['skipped'] += 1
                    continue
                
                # Find or create route
                route = get('SELECT id FROM routes WHERE name = ?', [route_name])
                if not route:
                    route_result = run(
                        'INSERT INTO routes (name, origin, destination, distanceKm) VALUES (?, ?, ?, ?)',
                        [route_name, 'Crawled', 'Crawled', 0]
                    )
                    route = {'id': route_result['id']}
                
                # Find or create bus
                if bus_code:
                    bus = get('SELECT id FROM buses WHERE code = ?', [bus_code])
                    if not bus:
                        bus_result = run(
                            'INSERT INTO buses (code, plateNumber, capacity, status) VALUES (?, ?, ?, ?)',
                            [bus_code, f'CRAWL-{bus_code}', 40, 'active']
                        )
                        bus = {'id': bus_result['id']}
                else:
                    # Create default bus for route
                    bus_result = run(
                        'INSERT INTO buses (code, plateNumber, capacity, status) VALUES (?, ?, ?, ?)',
                        [f"AUTO-{route_name[:4].upper()}", f"AUTO-{route_name[:4].upper()}", 40, 'active']
                    )
                    bus = {'id': bus_result['id']}
                
                # Find or create driver
                driver_name = schedule.get('driverName', 'Default Driver')
                driver = get('SELECT id FROM drivers WHERE fullName = ?', [driver_name])
                if not driver:
                    driver_result = run(
                        'INSERT INTO drivers (fullName, phone, status) VALUES (?, ?, ?)',
                        [driver_name, 'N/A', 'active']
                    )
                    driver = {'id': driver_result['id']}
                
                # Check if schedule exists
                existing_schedule = get(
                    'SELECT id FROM schedules WHERE routeId = ? AND busId = ? AND dayOfWeek = ? AND departureTime = ?',
                    [route['id'], bus['id'], day_of_week, departure_time]
                )
                
                if existing_schedule:
                    # Update existing schedule
                    run(
                        'UPDATE schedules SET arrivalTime = ?, driverId = ? WHERE id = ?',
                        [arrival_time, driver['id'], existing_schedule['id']]
                    )
                    results['updated'] += 1
                else:
                    # Create new schedule
                    run(
                        '''INSERT INTO schedules (routeId, busId, driverId, dayOfWeek, departureTime, arrivalTime, status)
                           VALUES (?, ?, ?, ?, ?, ?, ?)''',
                        [route['id'], bus['id'], driver['id'], day_of_week, departure_time, arrival_time, 'scheduled']
                    )
                    results['created'] += 1
            
            except Exception as e:
                logger.error(f"Error processing schedule {schedule}: {e}")
                results['errors'].append(f"Error processing row: {str(e)}")
        
        logger.info(f"Crawl complete: {results['created']} created, {results['updated']} updated")
        
        return jsonify({
            'ok': True,
            'results': results,
            'message': f"Crawl successful. Created: {results['created']}, Updated: {results['updated']}"
        }), 200
    
    except Exception as e:
        logger.error(f"Crawler error: {e}")
        return jsonify({'error': str(e)}), 500


@crawler_bp_enhanced.route('/admin/crawl/ocr', methods=['POST'])
@require_auth
@require_role('admin')
def extract_ocr():
    """
    Extract text from uploaded image using OCR
    Supports easyocr and pytesseract
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read file
        image_data = file.read()
        
        # Extract text
        text = extract_text_from_image(image_data)
        
        if text is None:
            return jsonify({'error': 'OCR not available or failed to extract text'}), 400
        
        return jsonify({
            'ok': True,
            'text': text,
            'filename': file.filename
        }), 200
    
    except Exception as e:
        logger.error(f"OCR error: {e}")
        return jsonify({'error': str(e)}), 500
