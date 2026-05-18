"""
Enhanced web crawler and OCR service for extracting schedule data
Supports multiple OCR methods and text extraction techniques
"""
import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional, Tuple
from io import BytesIO
from PIL import Image
from config import logger

# Optional OCR support - try multiple libraries
OCR_AVAILABLE = False
OCR_METHOD = None

try:
    import easyocr
    OCR_AVAILABLE = True
    OCR_METHOD = 'easyocr'
    logger.info("EasyOCR available")
except ImportError:
    pass

if not OCR_AVAILABLE:
    try:
        import pytesseract
        OCR_AVAILABLE = True
        OCR_METHOD = 'pytesseract'
        logger.info("Pytesseract available")
    except ImportError:
        logger.warning("No OCR library available. Install easyocr or pytesseract for OCR support.")


def strip_html_to_text(html: str) -> str:
    """Strip HTML tags and return plain text"""
    if not html:
        return ""
    try:
        soup = BeautifulSoup(html, 'html.parser')
        text = soup.get_text()
        return re.sub(r'\s+', ' ', text).strip()
    except Exception as e:
        logger.error(f"Error stripping HTML: {e}")
        return ""


def extract_text_from_image(image_data: bytes) -> Optional[str]:
    """Extract text from image using available OCR method"""
    if not OCR_AVAILABLE:
        logger.warning("OCR not available")
        return None
    
    try:
        image = Image.open(BytesIO(image_data))
        
        if OCR_METHOD == 'easyocr':
            reader = easyocr.Reader(['en', 'ar'])
            result = reader.readtext(image, detail=0)
            return '\n'.join(result)
        
        elif OCR_METHOD == 'pytesseract':
            return pytesseract.image_to_string(image)
        
    except Exception as e:
        logger.error(f"Error extracting text from image: {e}")
    
    return None


def extract_tables_from_html(html: str) -> List[List[str]]:
    """Extract all tables from HTML content"""
    tables = []
    try:
        soup = BeautifulSoup(html, 'html.parser')
        table_elements = soup.find_all('table')
        
        for table in table_elements:
            rows = table.find_all('tr')
            table_data = []
            
            for row in rows:
                cols = row.find_all(['td', 'th'])
                row_data = [col.get_text().strip() for col in cols]
                if row_data:
                    table_data.append(row_data)
            
            if table_data:
                tables.append(table_data)
    
    except Exception as e:
        logger.error(f"Error extracting tables: {e}")
    
    return tables


def parse_time(time_str: str) -> Optional[str]:
    """Parse and validate time string to HH:MM:SS format"""
    time_str = time_str.strip()
    
    # Match HH:MM or HH:MM:SS formats
    time_pattern = r'^(\d{1,2}):(\d{2})(?::(\d{2}))?$'
    match = re.match(time_pattern, time_str)
    
    if match:
        hour, minute, second = match.groups()
        second = second or "00"
        return f"{int(hour):02d}:{int(minute):02d}:{int(second):02d}"
    
    return None


def parse_schedule_row(row: List[str]) -> Optional[Dict]:
    """Parse a single schedule row from table data"""
    if len(row) < 4:
        return None
    
    try:
        # Try to extract route name, day, departure time, arrival time
        route_name = row[0].strip() if len(row) > 0 else None
        day_text = row[1].strip() if len(row) > 1 else None
        departure_str = row[2].strip() if len(row) > 2 else None
        arrival_str = row[3].strip() if len(row) > 3 else None
        
        if not all([route_name, day_text, departure_str, arrival_str]):
            return None
        
        # Normalize day of week
        day_of_week = normalize_day_of_week(day_text)
        if not day_of_week:
            return None
        
        # Parse times
        departure_time = parse_time(departure_str)
        arrival_time = parse_time(arrival_str)
        
        if not departure_time or not arrival_time:
            return None
        
        return {
            'routeName': route_name,
            'dayOfWeek': day_of_week,
            'departureTime': departure_time,
            'arrivalTime': arrival_time,
            'busCode': row[4].strip() if len(row) > 4 else f"BUS-{route_name[:3].upper()}",
            'driverName': row[5].strip() if len(row) > 5 else "Unknown Driver"
        }
    
    except Exception as e:
        logger.error(f"Error parsing schedule row {row}: {e}")
        return None


def normalize_day_of_week(day_text: str) -> Optional[str]:
    """Convert various day formats to standard 3-letter abbreviation"""
    day_text = day_text.strip().lower()
    
    day_map = {
        'sunday': 'Sun', 'sun': 'Sun', 'الأحد': 'Sun',
        'monday': 'Mon', 'mon': 'Mon', 'الاثنين': 'Mon',
        'tuesday': 'Tue', 'tue': 'Tue', 'الثلاثاء': 'Tue',
        'wednesday': 'Wed', 'wed': 'Wed', 'الأربعاء': 'Wed',
        'thursday': 'Thu', 'thu': 'Thu', 'الخميس': 'Thu',
        'friday': 'Fri', 'fri': 'Fri', 'الجمعة': 'Fri',
        'saturday': 'Sat', 'sat': 'Sat', 'السبت': 'Sat'
    }
    
    return day_map.get(day_text)


def crawl_url(url: str) -> Tuple[List[Dict], List[str]]:
    """
    Crawl a URL and extract schedule data
    
    Returns:
        Tuple of (schedules, errors)
    """
    schedules = []
    errors = []
    
    try:
        logger.info(f"Crawling URL: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Extract tables from HTML
        tables = extract_tables_from_html(response.text)
        
        if not tables:
            errors.append("No tables found in webpage")
            return schedules, errors
        
        # Parse all tables
        for table in tables:
            # Skip header row if present
            start_row = 1 if len(table) > 0 and any(
                'day' in str(cell).lower() or 'time' in str(cell).lower() 
                for cell in table[0]
            ) else 0
            
            for row in table[start_row:]:
                schedule = parse_schedule_row(row)
                if schedule:
                    schedules.append(schedule)
        
        logger.info(f"Extracted {len(schedules)} schedules from {url}")
    
    except requests.exceptions.Timeout:
        errors.append("Request timed out")
    except requests.exceptions.RequestException as e:
        errors.append(f"Network error: {str(e)}")
    except Exception as e:
        logger.error(f"Error crawling URL: {e}")
        errors.append(f"Crawling error: {str(e)}")
    
    return schedules, errors
