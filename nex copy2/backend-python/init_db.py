"""
Database initialization script.
Creates all tables and seeds default data (admin user, sample routes, buses, drivers).
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date, time
from config import settings, logger
from database import Base
from models import User, Bus, Driver, Route, Schedule
from security import hash_password


def init_database():
    """Initialize database with tables and seed data"""
    
    logger.info("=" * 60)
    logger.info("Starting Database Initialization")
    logger.info("=" * 60)
    
    try:
        # Create engine
        engine = create_engine(settings.database_url, echo=False)
        
        # Create all tables
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Database tables created successfully")
        
        # Create session
        SessionLocal = sessionmaker(bind=engine)
        db = SessionLocal()
        
        try:
            # Check if admin user exists
            admin_exists = db.query(User).filter(User.username == "admin").first()
            
            if not admin_exists:
                logger.info("Creating default admin user...")
                admin_user = User(
                    username="admin",
                    email="admin@tms.local",
                    password_hash=hash_password("admin"),
                    role="admin",
                    full_name="System Administrator",
                    is_active=True
                )
                db.add(admin_user)
                db.commit()
                logger.info("✓ Admin user created (username: admin, password: admin)")
            else:
                logger.info("✓ Admin user already exists")
            
            # Seed sample routes if none exist
            routes_count = db.query(Route).count()
            if routes_count == 0:
                logger.info("Seeding sample routes...")
                
                sample_routes = [
                    Route(
                        name="Route 1: Downtown - Campus",
                        origin="Downtown Terminal",
                        destination="Campus Main Gate",
                        distance_km=15.5,
                        estimated_duration_minutes=45,
                        description="Main route connecting downtown to university campus"
                    ),
                    Route(
                        name="Route 2: Campus - Residential",
                        origin="Campus Main Gate",
                        destination="Student Residential Area",
                        distance_km=8.2,
                        estimated_duration_minutes=25,
                        description="Route from campus to student housing"
                    ),
                    Route(
                        name="Route 3: City Loop",
                        origin="Downtown Terminal",
                        destination="Downtown Terminal",
                        distance_km=22.0,
                        estimated_duration_minutes=60,
                        description="Circular route covering major city areas"
                    ),
                ]
                
                db.add_all(sample_routes)
                db.commit()
                logger.info(f"✓ {len(sample_routes)} sample routes created")
            else:
                logger.info(f"✓ {routes_count} routes already exist")
            
            # Seed sample buses if none exist
            buses_count = db.query(Bus).count()
            if buses_count == 0:
                logger.info("Seeding sample buses...")
                
                sample_buses = [
                    Bus(
                        code="BUS001",
                        plate_number="ABC-1234",
                        capacity=45,
                        manufacturer="Mercedes-Benz",
                        model="Sprinter",
                        registration_year=2022,
                        status="active",
                        last_maintenance=datetime.now()
                    ),
                    Bus(
                        code="BUS002",
                        plate_number="ABC-1235",
                        capacity=50,
                        manufacturer="Volvo",
                        model="9700",
                        registration_year=2021,
                        status="active",
                        last_maintenance=datetime.now()
                    ),
                    Bus(
                        code="BUS003",
                        plate_number="ABC-1236",
                        capacity=40,
                        manufacturer="MAN",
                        model="Lion's City",
                        registration_year=2023,
                        status="active",
                        last_maintenance=datetime.now()
                    ),
                ]
                
                db.add_all(sample_buses)
                db.commit()
                logger.info(f"✓ {len(sample_buses)} sample buses created")
            else:
                logger.info(f"✓ {buses_count} buses already exist")
            
            # Seed sample drivers if none exist
            drivers_count = db.query(Driver).count()
            if drivers_count == 0:
                logger.info("Seeding sample drivers...")
                
                sample_drivers = [
                    Driver(
                        full_name="Ahmed Hassan",
                        phone="+1-555-0101",
                        email="ahmed@tms.local",
                        license_number="DL001",
                        license_expiry=date(2025, 12, 31),
                        status="active",
                        experience_years=10
                    ),
                    Driver(
                        full_name="Fatima Mohammed",
                        phone="+1-555-0102",
                        email="fatima@tms.local",
                        license_number="DL002",
                        license_expiry=date(2025, 12, 31),
                        status="active",
                        experience_years=8
                    ),
                    Driver(
                        full_name="Muhammad Ali",
                        phone="+1-555-0103",
                        email="muhammad@tms.local",
                        license_number="DL003",
                        license_expiry=date(2025, 12, 31),
                        status="active",
                        experience_years=15
                    ),
                ]
                
                db.add_all(sample_drivers)
                db.commit()
                logger.info(f"✓ {len(sample_drivers)} sample drivers created")
            else:
                logger.info(f"✓ {drivers_count} drivers already exist")
            
            # Seed sample schedules if none exist
            schedules_count = db.query(Schedule).count()
            if schedules_count == 0:
                logger.info("Seeding sample schedules...")
                
                # Get first route, bus, and driver for sample schedule
                route = db.query(Route).first()
                bus = db.query(Bus).first()
                driver = db.query(Driver).first()
                
                if route and bus and driver:
                    sample_schedules = [
                        Schedule(
                            route_id=route.id,
                            bus_id=bus.id,
                            driver_id=driver.id,
                            day_of_week="Monday",
                            departure_time=time(8, 0),
                            arrival_time=time(8, 45),
                            effective_from=date.today(),
                            effective_to=None,
                            is_active=True
                        ),
                        Schedule(
                            route_id=route.id,
                            bus_id=bus.id,
                            driver_id=driver.id,
                            day_of_week="Wednesday",
                            departure_time=time(14, 0),
                            arrival_time=time(14, 45),
                            effective_from=date.today(),
                            effective_to=None,
                            is_active=True
                        ),
                    ]
                    
                    db.add_all(sample_schedules)
                    db.commit()
                    logger.info(f"✓ {len(sample_schedules)} sample schedules created")
            else:
                logger.info(f"✓ {schedules_count} schedules already exist")
            
            logger.info("=" * 60)
            logger.info("✓ Database initialization completed successfully")
            logger.info("=" * 60)
            logger.info("")
            logger.info("Default Credentials:")
            logger.info("  Username: admin")
            logger.info("  Password: admin")
            logger.info("")
            logger.info("API Documentation:")
            logger.info("  http://localhost:3000/api/docs")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"Error during data seeding: {str(e)}")
            db.rollback()
            raise
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {str(e)}")
        raise


if __name__ == "__main__":
    init_database()
