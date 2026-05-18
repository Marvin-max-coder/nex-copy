import requests
from bs4 import BeautifulSoup
import re
from typing import List, Optional, Dict
from datetime import datetime, date
import io
from PIL import Image

# Optional OCR support - try multiple libraries
OCR_AVAILABLE = False
ocr_reader = None
ocr_method = None

try:
    import easyocr
    OCR_AVAILABLE = True
    ocr_method = 'easyocr'
except ImportError:
    pass

if not OCR_AVAILABLE:
    try:
        import pytesseract
        OCR_AVAILABLE = True
        ocr_method = 'pytesseract'
    except ImportError:
        pass


def strip_html_to_text(html: str) -> str:
    """Strip HTML tags and return plain text"""
    if not html:
        return ""
    soup = BeautifulSoup(html, 'html.parser')
    text = soup.get_text()
    return re.sub(r'\s+', ' ', text).strip()


def extract_jordan_governorates(text: str) -> List[str]:
    """Extract Jordan governorate names from text"""
    if not text:
        return []
    
    text = str(text or "")
    
    # Known Jordan governorates
    known_governorates = [
        'عمان',
        'الزرقاء',
        'إربد',
        'عجلون',
        'جرش',
        'المفرق',
        'البلقاء',
        'مادبا',
        'الكرك',
        'الطفيلة',
        'معان',
        'العقبة'
    ]
    
    # Find governorates in text
    found = []
    for gov in known_governorates:
        if gov in text:
            found.append(gov)
    
    return found


def extract_schedules_from_table(text: str) -> List[Dict]:
    """Parse schedule data from extracted text (from OCR or HTML)"""
    schedules = []
    
    # Split text into lines
    lines = text.strip().split('\n')
    
    # Regular expressions to match time patterns and Arabic text
    time_pattern = r'(\d{1,2}):(\d{2})'
    
    for line in lines:
        # Skip empty lines and headers
        if not line.strip() or 'جدول' in line or 'الجامعة' in line or 'الفصل' in line:
            continue
        
        # Try to extract time values from the line
        times = re.findall(time_pattern, line)
        if len(times) >= 2:
            try:
                # Extract start and end times
                start_hour, start_min = times[0]
                end_hour, end_min = times[1] if len(times) > 1 else times[0]
                
                departure_time = f"{start_hour}:{start_min}:00"
                arrival_time = f"{end_hour}:{end_min}:00"
                
                # Try to extract a day of week (0-6, Sun-Sat)
                day_of_week = 0  # Default to Sunday
                
                # Look for Arabic day names
                if 'السبت' in line:
                    day_of_week = 6
                elif 'الجمعة' in line:
                    day_of_week = 5
                elif 'الخميس' in line:
                    day_of_week = 4
                elif 'الأربعاء' in line:
                    day_of_week = 3
                elif 'الثلاثاء' in line:
                    day_of_week = 2
                elif 'الاثنين' in line:
                    day_of_week = 1
                elif 'الأحد' in line:
                    day_of_week = 0
                
                # Extract phone number if available
                phone = re.search(r'07\d{7,8}', line)
                phone_num = phone.group() if phone else ''
                
                # Extract route information (locations are typically at the end)
                # For now, create a generic schedule entry
                schedule = {
                    'route_id': 1,  # Will be matched later
                    'bus_id': 1,    # Will be matched later
                    'driver_id': 1,  # Will be matched later
                    'day_of_week': day_of_week,
                    'departure_time': departure_time,
                    'arrival_time': arrival_time,
                    'effective_from': str(date.today()),
                    'effective_to': None,
                    'phone': phone_num,
                    'raw_text': line
                }
                schedules.append(schedule)
            except (ValueError, IndexError):
                continue
    
    return schedules


def extract_ocr_text_from_image(image_bytes: bytes) -> str:
    """Extract text from image using available OCR method"""
    if not OCR_AVAILABLE:
        print("OCR not available - no OCR library found")
        return ""
    
    print(f"Using OCR method: {ocr_method}")
    
    try:
        # Open image from bytes
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # If image is too small, resize it for better OCR accuracy
        if image.size[0] < 300 or image.size[1] < 300:
            image = image.resize((image.size[0] * 2, image.size[1] * 2), Image.Resampling.LANCZOS)
        
        extracted_text = ""
        
        if ocr_method == 'easyocr':
            global ocr_reader
            # Initialize reader on first use (loads model lazily)
            if ocr_reader is None:
                print("Initializing easyocr reader...")
                ocr_reader = easyocr.Reader(['ar', 'en'], gpu=False)
            
            # Convert PIL image to numpy array for easyocr
            import numpy as np
            image_array = np.array(image)
            
            # Extract text using easyocr
            print("Running easyocr extraction...")
            results = ocr_reader.readtext(image_array, detail=0)
            extracted_text = '\n'.join(results)
            print(f"easyocr extracted {len(results)} text items")
            
        elif ocr_method == 'pytesseract':
            # Extract text using pytesseract
            print("Running pytesseract extraction...")
            extracted_text = pytesseract.image_to_string(image, lang='ara+eng')
            print(f"pytesseract extracted text length: {len(extracted_text)}")
        
        return extracted_text
        
    except Exception as e:
        print(f"OCR Error ({ocr_method}): {str(e)}")
        import traceback
        traceback.print_exc()
        return ""


def scrape_url_for_schedules(url: str) -> str:
    """Scrape website for schedule data"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, timeout=10, headers=headers)
        response.encoding = 'utf-8'
        
        if response.status_code != 200:
            return ""
        
        # Parse HTML and extract tables
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract all table data
        text_content = []
        
        # Get tables
        for table in soup.find_all('table'):
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                row_text = ' | '.join([cell.get_text(strip=True) for cell in cells])
                if row_text.strip():
                    text_content.append(row_text)
        
        # If no tables, get all text
        if not text_content:
            text_content = [soup.get_text()]
        
        return '\n'.join(text_content)
    except Exception as e:
        print(f"Scraping Error: {str(e)}")
        return ""


async def run_crawler_with_image(image_bytes: bytes, db_session=None) -> dict:
    """Process image with OCR and create schedules"""
    try:
        # Extract text from image using OCR
        extracted_text = extract_ocr_text_from_image(image_bytes)
        
        if not extracted_text:
            return {
                "success": False,
                "rowsProcessed": 0,
                "results": {
                    "created": 0,
                    "updated": 0,
                    "errors": ["Failed to extract text from image"]
                },
                "message": "OCR failed - no text could be extracted",
                "timestamp": str(datetime.now())
            }
        
        # Parse schedules from extracted text
        schedules = extract_schedules_from_table(extracted_text)
        
        created = 0
        errors = []
        
        # If database session provided, create schedules
        if db_session and schedules:
            from models import Schedule
            
            for sched in schedules:
                try:
                    # Skip creating duplicate entries
                    existing = db_session.query(Schedule).filter_by(
                        route_id=sched['route_id'],
                        bus_id=sched['bus_id'],
                        day_of_week=sched['day_of_week'],
                        departure_time=sched['departure_time']
                    ).first()
                    
                    if not existing:
                        # Convert time strings to time objects
                        from datetime import datetime as dt
                        dep_time = dt.strptime(sched['departure_time'], '%H:%M:%S').time()
                        arr_time = dt.strptime(sched['arrival_time'], '%H:%M:%S').time()
                        eff_from = dt.strptime(sched['effective_from'], '%Y-%m-%d').date()
                        
                        new_schedule = Schedule(
                            route_id=sched['route_id'],
                            bus_id=sched['bus_id'],
                            driver_id=sched['driver_id'],
                            day_of_week=sched['day_of_week'],
                            departure_time=dep_time,
                            arrival_time=arr_time,
                            effective_from=eff_from,
                            effective_to=None
                        )
                        db_session.add(new_schedule)
                        created += 1
                except Exception as e:
                    errors.append(f"Schedule creation error: {str(e)}")
            
            if created > 0:
                db_session.commit()
        
        return {
            "success": True,
            "rowsProcessed": len(schedules),
            "results": {
                "created": created,
                "updated": 0,
                "errors": errors
            },
            "message": f"Extracted {len(schedules)} schedules from image",
            "extractedText": extracted_text[:500],  # Return first 500 chars for debugging
            "timestamp": str(datetime.now())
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
            "message": f"Image processing failed: {str(e)}",
            "timestamp": str(datetime.now())
        }


async def run_crawler_with_url(url: str, db_session=None) -> dict:
    """Scrape URL and create schedules"""
    try:
        # Scrape URL for content
        content = scrape_url_for_schedules(url)
        
        if not content:
            return {
                "success": False,
                "rowsProcessed": 0,
                "results": {
                    "created": 0,
                    "updated": 0,
                    "errors": ["Failed to scrape URL"]
                },
                "message": "URL scraping failed - no content found",
                "timestamp": str(datetime.now())
            }
        
        # Parse schedules from content
        schedules = extract_schedules_from_table(content)
        
        created = 0
        errors = []
        
        # If database session provided, create schedules
        if db_session and schedules:
            from models import Schedule
            
            for sched in schedules:
                try:
                    existing = db_session.query(Schedule).filter_by(
                        route_id=sched['route_id'],
                        bus_id=sched['bus_id'],
                        day_of_week=sched['day_of_week'],
                        departure_time=sched['departure_time']
                    ).first()
                    
                    if not existing:
                        from datetime import datetime as dt
                        dep_time = dt.strptime(sched['departure_time'], '%H:%M:%S').time()
                        arr_time = dt.strptime(sched['arrival_time'], '%H:%M:%S').time()
                        eff_from = dt.strptime(sched['effective_from'], '%Y-%m-%d').date()
                        
                        new_schedule = Schedule(
                            route_id=sched['route_id'],
                            bus_id=sched['bus_id'],
                            driver_id=sched['driver_id'],
                            day_of_week=sched['day_of_week'],
                            departure_time=dep_time,
                            arrival_time=arr_time,
                            effective_from=eff_from,
                            effective_to=None
                        )
                        db_session.add(new_schedule)
                        created += 1
                except Exception as e:
                    errors.append(f"Schedule creation error: {str(e)}")
            
            if created > 0:
                db_session.commit()
        
        return {
            "success": True,
            "rowsProcessed": len(schedules),
            "results": {
                "created": created,
                "updated": 0,
                "errors": errors
            },
            "message": f"Extracted {len(schedules)} schedules from URL",
            "scrapedContent": content[:500],  # Return first 500 chars for debugging
            "timestamp": str(datetime.now())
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
            "message": f"URL scraping failed: {str(e)}",
            "timestamp": str(datetime.now())
        }


async def run_crawler_once() -> dict:
    """Run web crawler to fetch bus schedule data (placeholder)"""
    try:
        return {
            "success": True,
            "rowsProcessed": 0,
            "results": {
                "created": 0,
                "updated": 0,
                "errors": []
            },
            "message": "Crawler ready for image or URL processing",
            "timestamp": str(datetime.now())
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
            "message": f"Crawler failed: {str(e)}",
            "timestamp": str(datetime.now())
        }
