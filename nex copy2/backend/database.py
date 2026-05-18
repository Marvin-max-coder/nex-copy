import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'tms.sqlite')

def get_db_connection():
    """Get SQLite database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def run(sql, params=None):
    """Execute INSERT/UPDATE/DELETE and return lastrowid and changes"""
    if params is None:
        params = []
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    conn.commit()
    result = {'id': cursor.lastrowid, 'changes': cursor.rowcount}
    conn.close()
    return result

def get(sql, params=None):
    """Fetch single row"""
    if params is None:
        params = []
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def all(sql, params=None):
    """Fetch all rows"""
    if params is None:
        params = []
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def init_db():
    """Initialize database with schema"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            passwordHash TEXT NOT NULL,
            role TEXT NOT NULL,
            createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS buses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            plateNumber TEXT UNIQUE NOT NULL,
            capacity INTEGER DEFAULT 40,
            status TEXT DEFAULT 'active',
            createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS drivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullName TEXT NOT NULL,
            phone TEXT NOT NULL,
            licenseNumber TEXT,
            status TEXT DEFAULT 'active',
            createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            origin TEXT NOT NULL,
            destination TEXT NOT NULL,
            distanceKm REAL,
            createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            routeId INTEGER NOT NULL,
            busId INTEGER NOT NULL,
            driverId INTEGER NOT NULL,
            dayOfWeek TEXT NOT NULL,
            departureTime TEXT NOT NULL,
            arrivalTime TEXT NOT NULL,
            status TEXT DEFAULT 'scheduled',
            createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (routeId) REFERENCES routes (id),
            FOREIGN KEY (busId) REFERENCES buses (id),
            FOREIGN KEY (driverId) REFERENCES drivers (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trip_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheduleId INTEGER NOT NULL,
            busId INTEGER NOT NULL,
            eventType TEXT NOT NULL,
            eventTime DATETIME NOT NULL,
            notes TEXT,
            createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (scheduleId) REFERENCES schedules (id),
            FOREIGN KEY (busId) REFERENCES buses (id)
        )
    ''')
    
    # Create indexes
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_schedules_route ON schedules (routeId)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_schedules_day ON schedules (dayOfWeek)')

    conn.commit()
    conn.close()
    
    # Seed admin user if doesn't exist
    admin = get('SELECT * FROM users WHERE username = ?', ['admin'])
    if not admin:
        from routes.auth_utils import hash_password
        password_hash = hash_password('admin123')
        run('INSERT INTO users (username, passwordHash, role) VALUES (?, ?, ?)',
            ['admin', password_hash, 'admin'])
        
        # Create demo route
        route_result = run('INSERT INTO routes (name, origin, destination, distanceKm) VALUES (?, ?, ?, ?)',
                          ['Campus ↔ Downtown', 'Campus', 'Downtown', 6.5])
        
        # Create demo bus
        bus_result = run('INSERT INTO buses (code, plateNumber, capacity, status) VALUES (?, ?, ?, ?)',
                        ['BUS-01', 'ABC-123', 45, 'active'])
        
        # Create demo driver
        driver_result = run('INSERT INTO drivers (fullName, phone, status) VALUES (?, ?, ?)',
                           ['Demo Driver', '+1 (000) 000-0000', 'active'])
        
        # Create demo schedules
        run('''INSERT INTO schedules (routeId, busId, driverId, dayOfWeek, departureTime, arrivalTime)
               VALUES (?, ?, ?, ?, ?, ?)''',
            [route_result['id'], bus_result['id'], driver_result['id'], 'Mon', '08:00:00', '08:25:00'])
        
        run('''INSERT INTO schedules (routeId, busId, driverId, dayOfWeek, departureTime, arrivalTime)
               VALUES (?, ?, ?, ?, ?, ?)''',
            [route_result['id'], bus_result['id'], driver_result['id'], 'Wed', '14:00:00', '14:25:00'])
        
        print('✓ Admin user created (admin / admin123)')
        print('✓ Demo data seeded')
    else:
        print('✓ Admin user already exists')
    
    print('✓ Database initialized successfully')
