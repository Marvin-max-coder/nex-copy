# Transportation Management System (TMS) — System Design

## 1. Overview

The Transportation Management System is a **local web application** designed to manage bus schedules, routes, drivers, and vehicles for a campus transportation network. The system features two main interfaces:

- **User Module**: Search and view schedules, routes, and driver information
- **Admin Module**: Manage system data with CRUD operations and import tools

## 2. Architecture

### 2.1 Unified Local Server Architecture

```
┌─────────────────────────────────────────┐
│        Single Local Server (Port 4000)  │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────────────────────────┐   │
│  │   Flask Backend (Python 3.8+)    │   │
│  │ ┌─────────────────────────────┐  │   │
│  │ │ Static File Server           │  │   │
│  │ │ (frontend HTML/JS/CSS)       │  │   │
│  │ └─────────────────────────────┘  │   │
│  │ ┌─────────────────────────────┐  │   │
│  │ │ API Routes (Blueprints)      │  │   │
│  │ │ • auth.py (login/JWT)        │  │   │
│  │ │ • public.py (routes/schedules)  │   │
│  │ │ • admin.py (CRUD operations) │  │   │
│  │ │ • crawler.py (URL/OCR import)│  │   │
│  │ │ • search.py (smart search)   │  │   │
│  │ └─────────────────────────────┘  │   │
│  │ ┌─────────────────────────────┐  │   │
│  │ │ SQLite Database (local file)│  │   │
│  │ │ 6 tables, auto-initialized  │  │   │
│  │ └─────────────────────────────┘  │   │
│  └──────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘
      ↓
Browser (http://localhost:4000)
```

### 2.2 Key Design Decisions

#### **Single Server** ✅
- **Why**: Simplified deployment — one command (`npm run dev`) to run entire app
- **Benefit**: Perfect for local PC development; no separate frontend/backend
- **Trade-off**: Not scalable for production multi-user scenarios

#### **SQLite Database** ✅
- **Why**: File-based, zero setup, perfect for local development
- **Benefit**: No MySQL/PostgreSQL server installation required
- **Schema**: 6 normalized tables with foreign key constraints
- **File Location**: `backend/tms.sqlite` (auto-created on first run)

#### **Raw SQL Queries** (No ORM) ✅
- **Why**: Simplified from Sequelize, fewer dependencies
- **Benefit**: Direct control, easier debugging, minimal abstraction
- **Risk**: Manual SQL injection prevention (using parameterized queries)

#### **JWT Authentication** ✅
- **Why**: Stateless, perfect for local webapp
- **Token Expiry**: 12 hours
- **Storage**: Browser localStorage, auto-cleared on logout

#### **Unified Frontend** (No SPA Framework) ✅
- **Why**: Vanilla JavaScript, no build step needed
- **Benefit**: Fast, lightweight, runs directly from backend static files
- **Architecture**: Page-based (index.html, login.html, admin.html) served from same origin

---

## 3. Database Schema

### 3.1 Entity-Relationship Diagram

```
users
├── id (PK)
├── username (UNIQUE)
├── passwordHash (bcrypt)
├── role (admin/user)
├── createdAt, updatedAt

buses
├── id (PK)
├── code (UNIQUE)
├── plateNumber (UNIQUE)
├── capacity
├── status (active/inactive)
├── createdAt, updatedAt

drivers
├── id (PK)
├── fullName
├── phone
├── licenseNumber
├── status
├── createdAt, updatedAt

routes
├── id (PK)
├── name
├── origin
├── destination
├── distanceKm
├── createdAt, updatedAt

schedules ⭐
├── id (PK)
├── routeId (FK → routes)
├── busId (FK → buses)
├── driverId (FK → drivers)
├── dayOfWeek (TEXT: 'Mon', 'Tue', etc)
├── departureTime (HH:MM:SS)
├── arrivalTime (HH:MM:SS)
├── effectiveFrom (date)
├── effectiveTo (nullable)
├── createdAt, updatedAt

trip_events
├── id (PK)
├── scheduleId (FK → schedules)
├── busId (FK → buses)
├── eventType (departed/arrived/delayed)
├── eventTime
├── notes
├── createdAt, updatedAt
```

### 3.2 Key Field Design

**`dayOfWeek` (TEXT)**: Stores day names as strings ('Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat')
- Changed from INTEGER (0-6) for clarity and direct readability
- Validated on both frontend and backend
- Compatible with web crawler OCR parsing

**`departureTime` & `arrivalTime` (TEXT)**: Stored as HH:MM:SS
- Direct string storage enables sorting and filtering without conversion
- Frontend converts to human-readable format on display

---

## 4. API Design

### 4.1 Endpoint Categories

| Category | Auth | Purpose |
|----------|------|---------|
| **Auth** | ❌ | Login, token generation |
| **Public** | ❌ | Search, view schedules (user-facing) |
| **Admin** | ✅ Admin | CRUD buses, drivers, routes, schedules |
| **Crawler** | ✅ Admin | Import schedules via URL scraping or image OCR |
| **Health** | ❌ | Liveness check |

### 4.2 Request/Response Patterns

**Request**:
```json
{
  "method": "GET/POST/PUT/DELETE",
  "headers": {
    "Authorization": "Bearer <JWT_TOKEN>",
    "Content-Type": "application/json"
  },
  "body": { ... }
}
```

**Success Response** (200, 201):
```json
{
  "ok": true,
  "data": { ... } // or array
}
```

**Error Response** (400, 401, 500):
```json
{
  "error": "Description of error",
  "details": "Additional context (optional)"
}
```

---

## 5. Frontend Architecture

### 5.1 Page Structure

```
Frontend (http://localhost:4000)
├── index.html (User Module)
│   ├── assets/app.js (Vanilla JS)
│   ├── assets/styles.css
│   └── Features:
│       ├── Natural language search
│       ├── Route/Schedule filtering
│       └── Arrival prediction button
│
├── login.html (Admin Login)
│   ├── assets/login.js
│   └── Features:
│       ├── Username/password entry
│       ├── Token storage in localStorage
│       └── Session timeout
│
└── admin.html (Admin Panel)
    ├── assets/admin.js (Multi-tab UI)
    └── Tabs:
        ├── Buses (CRUD)
        ├── Drivers (CRUD)
        ├── Routes (CRUD)
        ├── Schedules (CRUD, dayOfWeek as dropdown)
        └── Crawler
            ├── Image upload → OCR scanning
            └── URL input → HTML scraping
```

### 5.2 Session Management

```javascript
// Session Management Logic
1. User lands on admin.html → Check localStorage token
2. If no token → Redirect to login.html
3. If token exists → Show admin panel
4. Logout button → Clear token + redirect to login
```

---

## 6. Security Model

### 6.1 Authentication Flow

```
1. POST /auth/login
   ├── Input: { username, password }
   ├── Validation: Check vs database
   ├── Password: bcryptjs compare (10 salt rounds)
   ├── Token: JWT signed with JWT_SECRET (12hr expiry)
   └── Response: { ok: true, token: "eyJhbGc..." }

2. Protected Routes (Admin)
   ├── Check: Authorization header "Bearer <token>"
   ├── Verify: jwt.verify(token, JWT_SECRET)
   ├── Extract: Decode user ID & role
   ├── Authorize: Check role === 'admin'
   └── Proceed: Call route handler OR 401/403 error
```

### 6.2 Security Considerations

| Risk | Mitigation |
|------|-----------|
| SQL Injection | Parameterized queries (?) + input validation |
| XSS Attacks | No `innerHTML`, only `textContent`; escape HTML |
| CSRF | Token in Authorization header (not cookie) |
| Weak Passwords | Enforced at schema level (app requirement) |
| Token Leakage | HTTPS required in production; localStorage used in dev |
| Brute Force | No rate limiting (add in production) |

---

## 7. Crawler Feature

### 7.1 Data Import Workflow

```
User selects data source
├─ Option A: Image File
│  ├── Upload via multipart form
│  ├── Tesseract.js OCR recognition
│  ├── Extract text from image buffer
│  └── Parse day names + times
│
└─ Option B: Website URL
   ├── axios.get(url)
   ├── cheerio.load() parse HTML
   ├── Extract <table> rows
   └── Parse columns for day/times

↓
Parse Output
├── Extract day name: ['Sun', 'Mon', 'Tue', ...]
├── Extract times: /(\d{1,2}:\d{2}(:\d{2})?)/g
├── Validate dayOfWeek: Must be valid day name
└── Combine into schedule objects

↓
Database Operations
├── Check/create route (from name)
├── Check/create bus (from code)
├── Check/create driver (from name)
├── Create schedule with all references
└── Return: { created: #, updated: #, errors: [...] }
```

### 7.2 Example Parsed Output

**Input** (image/URL):
```
Monday: 08:00 - 08:25
Tuesday: 09:00 - 09:30
```

**Parsed**:
```javascript
[
  {
    day: 'Mon',
    departureTime: '08:00:00',
    arrivalTime: '08:25:00',
    busCode: 'BUS-01',
    driverName: 'John Doe',
    routeName: 'Campus ↔ Downtown'
  },
  // ... more records
]
```

---

## 8. Dependency Stack

### 8.1 Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `Flask` | 3.0.0 | Web framework |
| `Flask-CORS` | 4.0.0 | CORS support |
| `sqlite3` | Built-in | Database driver |
| `bcrypt` | 4.1.2 | Password hashing |
| `PyJWT` | 2.12.1 | JWT tokens |
| `requests` | 2.31.0 | HTTP client (crawler) |
| `beautifulsoup4` | 4.12.2 | HTML parser (crawler) |
| `python-dotenv` | 1.0.0 | Environment config |

### 8.2 Why These Choices?

- **Flask**: Minimal, unopinionated, perfect for API + static serving
- **SQLite3**: Zero-config, file-based, ideal for local dev
- **Raw SQL**: Direct control, built into Flask with sqlite3
- **bcrypt**: Industry standard for password hashing
- **BeautifulSoup4**: Lightweight HTML parser for web scraping
- **PyJWT**: Pure Python JWT implementation
- **Flask-CORS**: Simple CORS configuration for Flask

---

## 9. Configuration

### 9.1 Environment Variables (.env)

```bash
# Server
PORT=4000
JWT_SECRET=change-me  # ⚠️ Change in production!

# ML Service (optional, for predictions)
ML_SERVICE_BASE_URL=http://localhost:8000

# Admin Auto-seed (first run only)
SEED_ADMIN_USERNAME=admin
SEED_ADMIN_PASSWORD=admin123
```

### 9.2 Database Initialization

On first run:
1. Create 6 tables (if not exist)
2. Create admin user (if not exist)
3. Seed demo route, bus, driver, schedule
4. Console output shows all steps

---

## 10. File Structure

```
backend/
├── app.py                  # Entry point, Flask setup, static serving
├── database.py             # SQLite initialization & schema
├── config.py               # Configuration management (optional)
├── requirements.txt        # Python dependencies
├── .env                    # Configuration variables
├── tms.sqlite              # Database file (auto-created)
│
├── routes/
│   ├── auth.py            # POST /api/auth/login endpoint
│   ├── public.py          # GET endpoints (routes, schedules, search)
│   ├── admin.py           # CRUD endpoints (buses, drivers, routes, schedules)
│   ├── crawler.py         # POST /api/admin/crawl/run (web scraping)
│   ├── crawler_enhanced.py # Enhanced crawler functionality
│   └── search.py          # Smart search across all tables
│
├── services/
│   ├── crawler_enhanced.py # Reusable crawler logic
│   └── search.py          # Reusable search logic
│
├── logs/
│   └── tms.log            # Application logs
│
└── __pycache__/           # Python cache (git-ignored)

frontend/
├── index.html             # User module (public page)
├── login.html             # Admin login form
├── admin.html             # Admin CRUD dashboard
└── assets/
    ├── app.js             # User module logic (index.html)
    ├── login.js           # Login logic (login.html)
    ├── admin.js           # Admin dashboard logic (admin.html)
    └── styles.css         # CSS styling for all pages

ml-service/
├── app.py                 # Flask ML prediction service (port 5000)
├── requirements.txt       # ML dependencies
└── prediction/
    ├── predictor.py       # Main prediction orchestrator
    └── baseline.py        # Fallback baseline predictions

root files/
├── README.md              # Main project documentation
├── DESIGN.md              # This file (architecture overview)
├── FILE_DOCUMENTATION.md  # Detailed file documentation
├── EVALUATION_REPORT.md   # Testing & evaluation results
├── .env.example           # Environment template
├── .gitignore             # Git ignore rules
└── .git/                  # Git repository
```

---

## 11. Deployment & Running

### 11.1 Local Development

```bash
# First time setup
python -m venv .venv              # Create virtual environment
.venv\Scripts\activate             # Activate (Windows)
# or: source .venv/bin/activate   # Activate (macOS/Linux)

pip install -r backend/requirements.txt  # Install dependencies
python backend/app.py              # Start server on port 4000

# Open browser
http://localhost:4000              # User module
http://localhost:4000/login.html   # Admin login (admin/admin123)
http://localhost:4000/admin.html   # Admin dashboard
```

### 11.2 Optional: Start ML Service

```bash
# In separate terminal
pip install -r ml-service/requirements.txt
python ml-service/app.py  # Runs on port 5000
```

### 11.3 Production Considerations

> **Note**: This system is designed for local/single-user development.
> For production, consider:

1. **Framework**: Consider FastAPI or Django for larger deployments
2. **Database**: Migrate to PostgreSQL/MySQL for multi-user scalability
3. **Authentication**: Add rate limiting, password policies, 2FA
4. **Deployment**: Use WSGI (Gunicorn), Docker, cloud hosting (AWS/Heroku)
5. **API**: Add request logging, monitoring, rate limiting middleware
6. **Frontend**: Consider React/Vue for complex SPA needs
7. **SSL/TLS**: HTTPS only, secure secret management
8. **Backup**: Automated database backups
9. **Monitoring**: Application monitoring, error tracking (Sentry)

---

## Summary

The TMS follows a **minimalist, unified architecture** optimized for local development:

✅ Single server, single port, single database file
✅ No external dependencies (MySQL, Redis, etc.)
✅ Flask + SQLite for simplicity and ease of deployment
✅ JWT-based authentication with session management
✅ Clean API design with parameterized SQL
✅ Web crawler for automated data import (URL & OCR)
✅ Role-based access control (admin-only features)
✅ Comprehensive documentation and testing

**Perfect for**: Campus transportation management, development/testing, learning

**Not recommended for**: Large-scale production, millions of users, complex workflows, real-time updates
