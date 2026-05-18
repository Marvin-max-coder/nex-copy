from flask import Blueprint, request, jsonify
import requests
from bs4 import BeautifulSoup
from database import get, all, run
from routes.auth_utils import require_auth, require_role
# import pytesseract
# from PIL import Image
# import io

crawler_bp = Blueprint('crawler', __name__)

VALID_DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']

@crawler_bp.route('/admin/crawl/run', methods=['POST'])
@require_auth
@require_role('admin')
def run_crawler():
    """Crawl schedules from URL"""
    try:
        url = request.form.get('url')
        table_data = []
        results = {'created': 0, 'updated': 0, 'errors': []}
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Web scraping from URL
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find table rows
            rows = soup.find_all('tr')
            if not rows:
                rows = soup.find_all(class_='schedule-row')
            
            if not rows:
                return jsonify({
                    'ok': True,
                    'results': results,
                    'note': 'No schedule data found in page'
                }), 200
            
            for row in rows:
                cells = row.find_all('td')
                if not cells:
                    cells = row.find_all(class_='cell')
                
                if len(cells) < 5:
                    continue
                
                table_data.append({
                    'routeName': cells[0].get_text().strip(),
                    'busCode': cells[1].get_text().strip(),
                    'dayOfWeek': cells[2].get_text().strip(),
                    'departureTime': cells[3].get_text().strip(),
                    'arrivalTime': cells[4].get_text().strip()
                })
        except Exception as e:
            results['errors'].append(str(e))
            return jsonify({
                'ok': False,
                'results': results,
                'rowsProcessed': len(table_data),
                'error': f'Partial fetch - {str(e)}'
            }), 206
        
        # Process all rows
        for row in table_data:
            try:
                route_name = row.get('routeName', '').strip()
                bus_code = row.get('busCode', '').strip()
                day_of_week = row.get('dayOfWeek', '').strip()
                departure_time = row.get('departureTime', '').strip()
                arrival_time = row.get('arrivalTime', '').strip()
                
                # Skip empty values
                if not all([route_name, bus_code, day_of_week, departure_time, arrival_time]):
                    continue
                
                # Validate
                if day_of_week not in VALID_DAYS:
                    continue
                
                import re
                if not (re.match(r'^\d{2}:\d{2}(:\d{2})?$', departure_time) and 
                        re.match(r'^\d{2}:\d{2}(:\d{2})?$', arrival_time)):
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
                bus = get('SELECT id FROM buses WHERE code = ?', [bus_code])
                if not bus:
                    bus_result = run(
                        'INSERT INTO buses (code, plateNumber, capacity, status) VALUES (?, ?, ?, ?)',
                        [bus_code, f'CRAWL-{bus_code}', 40, 'active']
                    )
                    bus = {'id': bus_result['id']}
                
                # Find driver (or create a placeholder)
                driver = get('SELECT id FROM drivers WHERE fullName = ?', ['Default Driver'])
                if not driver:
                    driver_result = run(
                        'INSERT INTO drivers (fullName, phone, licenseNumber, status) VALUES (?, ?, ?, ?)',
                        ['Default Driver', '000-000-0000', 'N/A', 'active']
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
                        'INSERT INTO schedules (routeId, busId, driverId, dayOfWeek, departureTime, arrivalTime, status) VALUES (?, ?, ?, ?, ?, ?, ?)',
                        [route['id'], bus['id'], driver['id'], day_of_week, departure_time, arrival_time, 'scheduled']
                    )
                    results['created'] += 1
            
            except Exception as e:
                results['errors'].append(f'Error processing row: {row} - {str(e)}')

        return jsonify({
            'ok': True,
            'results': results,
            'rowsProcessed': len(table_data)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# @crawler_bp.route('/admin/crawl/ocr', methods=['POST'])
# @require_auth
# @require_role('admin')
# def run_ocr():
#     """Extract text from image via OCR"""
#     if 'file' not in request.files:
#         return jsonify({'error': 'No file part'}), 400
    
#     file = request.files['file']
#     if file.filename == '':
#         return jsonify({'error': 'No selected file'}), 400
    
#     try:
#         img_bytes = file.read()
#         img = Image.open(io.BytesIO(img_bytes))
#         text = pytesseract.image_to_string(img)
#         return jsonify({'text': text}), 200
#     except Exception as e:
#         return jsonify({'error': f'OCR failed: {str(e)}'}), 500
