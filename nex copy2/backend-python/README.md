# Python Backend for TMS (Bus Management System)

This is a Python backend for the Transit Management System built with FastAPI.

## Features

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: ORM for database operations
- **JWT Authentication**: Secure token-based authentication
- **CORS Support**: Cross-origin resource sharing enabled
- **Role-Based Access Control**: Admin and student roles
- **Smart Search**: Search across routes, buses, drivers, and schedules
- **Prediction Service**: Integration with ML service for arrival predictions
- **Web Crawler**: Service for scraping bus schedule data

## Project Structure

```
backend-python/
├── main.py                 # Main FastAPI application
├── config.py              # Configuration settings
├── database.py            # Database connection setup
├── models.py              # SQLAlchemy models
├── schemas.py             # Pydantic schemas for validation
├── security.py            # Authentication and security utilities
├── init_db.py             # Database initialization script
├── requirements.txt       # Python dependencies
├── .env.example            # Environment variables template
├── routes/
│   ├── auth.py            # Authentication endpoints
│   ├── public.py          # Public endpoints (search, predictions, etc.)
│   └── admin.py           # Admin endpoints (CRUD operations)
└── services/
    ├── crawler.py         # Web scraping service
    ├── prediction.py      # ML service integration
    └── search.py          # Smart search functionality
```

## Installation

1. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Seed database with sample data** (optional):
```bash
python seed_db.py
```

## Running the Server

### Development Mode (with auto-reload)
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 3000 --reload
```

### Production Mode
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 3000 --workers 4
```

The server will start at `http://localhost:3000`  
API Documentation: `http://localhost:3000/docs` (interactive Swagger UI)

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login with username and password

### Public Routes
- `GET /api/v1/routes` - Get all routes
- `GET /api/v1/schedules` - Get schedules (optionally filtered by route_id)
- `GET /api/v1/drivers/{id}` - Get driver by ID
- `GET /api/v1/search?q=query` - Smart search
- `GET /api/v1/predictions/arrival?schedule_id=id` - Get arrival prediction

### Admin Routes (Require Admin Role)
**Buses:**
- `GET /api/v1/admin/buses` - Get all buses
- `POST /api/v1/admin/buses` - Create a new bus
- `PUT /api/v1/admin/buses/{id}` - Update a bus
- `DELETE /api/v1/admin/buses/{id}` - Delete a bus

**Drivers:**
- `GET /api/v1/admin/drivers` - Get all drivers
- `POST /api/v1/admin/drivers` - Create a new driver
- `PUT /api/v1/admin/drivers/{id}` - Update a driver
- `DELETE /api/v1/admin/drivers/{id}` - Delete a driver

**Routes:**
- `GET /api/v1/admin/routes` - Get all routes
- `POST /api/v1/admin/routes` - Create a new route
- `PUT /api/v1/admin/routes/{id}` - Update a route
- `DELETE /api/v1/admin/routes/{id}` - Delete a route

**Schedules:**
- `GET /api/v1/admin/schedules` - Get all schedules
- `POST /api/v1/admin/schedules` - Create a new schedule
- `DELETE /api/v1/admin/schedules/{id}` - Delete a schedule

**Bookings:**
- `GET /api/v1/admin/bookings` - Get all bookings
- `POST /api/v1/admin/bookings` - Create a new booking
- `PUT /api/v1/admin/bookings/{id}` - Update booking status
- `DELETE /api/v1/admin/bookings/{id}` - Cancel booking

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. After logging in, include the token in requests:

```
Authorization: Bearer <token>
```

## Default Test Credentials

After running `python seed_db.py`, you can login with:
- **Username**: `admin`
- **Password**: `admin`

Additional test accounts created:
- **Student 1**: `student1` / `password123`
- **Student 2**: `student2` / `password123`
- **Driver 1**: `driver1` / `password123`

⚠️ **IMPORTANT**: Change all credentials immediately in production!

## Database

The backend uses **SQLite** by default (file: `tms.sqlite`). This is ideal for development and testing.

Database schema includes:
- **Users**: Student, Admin, Driver roles with JWT authentication
- **Buses**: Vehicle inventory with maintenance tracking
- **Drivers**: Driver information with license management
- **Routes**: Bus routes with origin/destination
- **Schedules**: Route schedules mapped to drivers and buses
- **Bookings**: Student booking management

### Database Configuration

Edit `backend-python/.env` to change database:

```
# SQLite (default)
DATABASE_URL=sqlite:///./tms.sqlite

# PostgreSQL (production)
DATABASE_URL=postgresql://user:password@localhost:5432/tms
```

## Environment Variables

Key configuration options in `.env`:

- `ENVIRONMENT` - development/testing/production (default: development)
- `SERVER_HOST` - Server host (default: 0.0.0.0)
- `SERVER_PORT` - Server port (default: 3000)
- `JWT_SECRET` - Secret key for JWT signing (CHANGE IN PRODUCTION!)
- `JWT_EXPIRATION_HOURS` - Access token expiry (default: 12)
- `JWT_REFRESH_EXPIRATION_DAYS` - Refresh token expiry (default: 7)
- `CORS_ORIGINS` - Allowed CORS origins (default: *)
- `LOG_LEVEL` - Logging level (DEBUG/INFO/WARNING/ERROR, default: DEBUG)
- `ML_SERVICE_BASE_URL` - ML service URL (default: http://localhost:8000)
- `DATABASE_URL` - Database connection string
- `JWT_SECRET` - Secret key for JWT signing
- `ML_SERVICE_BASE_URL` - URL for ML prediction service

## Development

### Run tests (when available)
```bash
pytest
```

### Format code
```bash
black .
```

### Lint code
```bash
flake8 .
```

## Migration from JavaScript

This Python backend is a complete port of the original JavaScript backend with the following changes:

- **Framework**: Express.js → FastAPI
- **ORM**: Sequelize → SQLAlchemy
- **Language**: JavaScript → Python
- **Package Manager**: npm → pip
- **Server**: Node.js → Python + Uvicorn

All API endpoints and functionality remain the same. The database schema is compatible with both versions.

## Support

For issues or questions, please refer to the main project documentation.
