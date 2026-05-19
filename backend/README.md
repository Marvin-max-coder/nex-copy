# Transportation Management System (TMS) - Python Backend

This is a Python-based backend for the Transportation Management System, replacing the previous Node.js Express backend.

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# If using virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

### Running the Server

```bash
python app.py
```

The server will start on http://localhost:4000

## Features

- **Authentication**: JWT-based login system
- **CRUD Operations**: Manage buses, drivers, routes, and schedules
- **Search**: Natural language search across entities
- **Web Crawler**: Import schedules from URLs via web scraping
- **OCR**: Extract schedules from images
- **Database**: SQLite with proper schema and foreign keys

## API Endpoints

### Authentication
- `POST /auth/login` - Login and get JWT token

### Public Routes (no auth required)
- `GET /public/routes` - Get all routes
- `GET /public/schedules` - Get schedules (with optional route filter)
- `GET /public/drivers/:id` - Get driver info
- `GET /public/search` - Natural language search
- `GET /public/predictions/arrival` - Get arrival prediction

### Admin Routes (auth required)
- `GET /admin/buses` - Get all buses
- `POST /admin/buses` - Create bus
- `PUT /admin/buses/:id` - Update bus
- `DELETE /admin/buses/:id` - Delete bus

- `GET /admin/drivers` - Get all drivers
- `POST /admin/drivers` - Create driver
- `PUT /admin/drivers/:id` - Update driver
- `DELETE /admin/drivers/:id` - Delete driver

- `GET /admin/routes` - Get all routes
- `POST /admin/routes` - Create route
- `PUT /admin/routes/:id` - Update route
- `DELETE /admin/routes/:id` - Delete route

- `GET /admin/schedules` - Get all schedules
- `POST /admin/schedules` - Create schedule
- `DELETE /admin/schedules/:id` - Delete schedule

- `POST /admin/crawl/run` - Run crawler (URL or image)

## Default Credentials

- Username: `admin`
- Password: `admin123`

## Technology Stack

- **Framework**: Flask 3.0.0
- **Database**: SQLite3
- **Authentication**: JWT
- **Password Hashing**: bcrypt
- **Web Scraping**: requests + BeautifulSoup4
- **OCR**: pytesseract
- **CORS**: Flask-CORS

## Project Structure

```
backend/
├── app.py                 # Main Flask app
├── database.py            # Database connection and helpers
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── tms.sqlite             # SQLite database
└── routes/
    ├── __init__.py
    ├── auth_utils.py      # Authentication utilities
    ├── auth.py            # Authentication routes
    ├── public.py          # Public routes (search, schedules)
    ├── admin.py           # Admin CRUD routes
    └── crawler.py         # Web crawler and OCR routes
```
