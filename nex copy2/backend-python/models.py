from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text, Enum as SQLEnum, Index, Boolean, Time, Date, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum
from datetime import datetime, time, date


class RoleEnum(str, enum.Enum):
    """User roles in the system"""
    STUDENT = "student"
    ADMIN = "admin"
    DRIVER = "driver"


class StatusEnum(str, enum.Enum):
    """Status enumeration for buses and drivers"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"


class BookingStatusEnum(str, enum.Enum):
    """Booking/Reservation status"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class User(Base):
    """User model for authentication and roles"""
    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_username", "username"),
        Index("ix_users_email", "email"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, comment="Unique username for login")
    email = Column(String(128), unique=True, nullable=False, comment="User email address")
    password_hash = Column(String(255), nullable=False, comment="Bcrypt hashed password")
    role = Column(SQLEnum(RoleEnum), nullable=False, default=RoleEnum.STUDENT, comment="User role")
    full_name = Column(String(128), nullable=True, comment="User's full name")
    is_active = Column(Boolean, default=True, comment="Account active status")
    last_login = Column(DateTime, nullable=True, comment="Last login timestamp")
    created_at = Column(DateTime, server_default=func.now(), comment="Account creation time")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="Last update time")
    
    # Relationships
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"


class Bus(Base):
    """Bus model for transportation fleet"""
    __tablename__ = "buses"
    __table_args__ = (
        Index("ix_buses_code", "code"),
        Index("ix_buses_plate_number", "plate_number"),
        Index("ix_buses_status", "status"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(32), unique=True, nullable=False, comment="Bus identification code")
    plate_number = Column(String(32), unique=True, nullable=False, comment="License plate number")
    capacity = Column(Integer, nullable=False, default=40, comment="Passenger capacity")
    manufacturer = Column(String(128), nullable=True, comment="Bus manufacturer")
    model = Column(String(128), nullable=True, comment="Bus model")
    registration_year = Column(Integer, nullable=True, comment="Year of registration")
    status = Column(SQLEnum(StatusEnum), nullable=False, default=StatusEnum.ACTIVE, comment="Current status")
    last_maintenance = Column(DateTime, nullable=True, comment="Last maintenance date")
    created_at = Column(DateTime, server_default=func.now(), comment="Record creation time")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="Last update time")
    
    # Relationships
    schedules = relationship("Schedule", back_populates="bus", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="bus", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Bus(id={self.id}, code={self.code}, capacity={self.capacity})>"


class Driver(Base):
    """Driver model for staff management"""
    __tablename__ = "drivers"
    __table_args__ = (
        Index("ix_drivers_phone", "phone"),
        Index("ix_drivers_license_number", "license_number"),
        Index("ix_drivers_status", "status"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(128), nullable=False, comment="Driver's full name")
    phone = Column(String(32), nullable=False, comment="Driver's phone number")
    email = Column(String(128), nullable=True, comment="Driver's email address")
    license_number = Column(String(64), unique=True, nullable=False, comment="Driver's license number")
    license_expiry = Column(Date, nullable=True, comment="License expiration date")
    status = Column(SQLEnum(StatusEnum), nullable=False, default=StatusEnum.ACTIVE, comment="Employment status")
    experience_years = Column(Integer, nullable=True, comment="Years of driving experience")
    created_at = Column(DateTime, server_default=func.now(), comment="Record creation time")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="Last update time")
    
    # Relationships
    schedules = relationship("Schedule", back_populates="driver", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Driver(id={self.id}, full_name={self.full_name}, phone={self.phone})>"


class Route(Base):
    """Route model for transportation paths"""
    __tablename__ = "routes"
    __table_args__ = (
        Index("ix_routes_origin", "origin"),
        Index("ix_routes_destination", "destination"),
        UniqueConstraint("origin", "destination", name="uq_routes_origin_destination"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), nullable=False, comment="Route name/identifier")
    origin = Column(String(128), nullable=False, comment="Starting point")
    destination = Column(String(128), nullable=False, comment="Ending point")
    distance_km = Column(Float, nullable=True, comment="Route distance in kilometers")
    estimated_duration_minutes = Column(Integer, nullable=True, comment="Estimated travel time in minutes")
    description = Column(Text, nullable=True, comment="Route description and stops")
    created_at = Column(DateTime, server_default=func.now(), comment="Record creation time")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="Last update time")
    
    # Relationships
    schedules = relationship("Schedule", back_populates="route", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Route(id={self.id}, name={self.name}, {self.origin} -> {self.destination})>"


class Schedule(Base):
    """Schedule model for bus timings"""
    __tablename__ = "schedules"
    __table_args__ = (
        Index("ix_schedules_route_id", "route_id"),
        Index("ix_schedules_bus_id", "bus_id"),
        Index("ix_schedules_driver_id", "driver_id"),
        Index("ix_schedules_day_of_week", "day_of_week"),
        UniqueConstraint("route_id", "bus_id", "day_of_week", "departure_time", name="uq_schedules_unique"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    route_id = Column(Integer, ForeignKey("routes.id", ondelete="CASCADE"), nullable=False, comment="Associated route")
    bus_id = Column(Integer, ForeignKey("buses.id", ondelete="CASCADE"), nullable=False, comment="Assigned bus")
    driver_id = Column(Integer, ForeignKey("drivers.id", ondelete="CASCADE"), nullable=False, comment="Assigned driver")
    day_of_week = Column(String(32), nullable=False, comment="Day of week (Monday, Tuesday, etc.)")
    departure_time = Column(Time, nullable=False, comment="Departure time")
    arrival_time = Column(Time, nullable=False, comment="Arrival time")
    effective_from = Column(Date, nullable=False, comment="Schedule validity start date")
    effective_to = Column(Date, nullable=True, comment="Schedule validity end date")
    is_active = Column(Boolean, default=True, comment="Schedule active status")
    created_at = Column(DateTime, server_default=func.now(), comment="Record creation time")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="Last update time")
    
    # Relationships
    route = relationship("Route", back_populates="schedules")
    bus = relationship("Bus", back_populates="schedules")
    driver = relationship("Driver", back_populates="schedules")
    bookings = relationship("Booking", back_populates="schedule", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Schedule(id={self.id}, route_id={self.route_id}, day_of_week={self.day_of_week})>"


class Booking(Base):
    """Booking/Reservation model for student seat reservations"""
    __tablename__ = "bookings"
    __table_args__ = (
        Index("ix_bookings_user_id", "user_id"),
        Index("ix_bookings_schedule_id", "schedule_id"),
        Index("ix_bookings_bus_id", "bus_id"),
        Index("ix_bookings_status", "status"),
        Index("ix_bookings_booking_date", "booking_date"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="Booking student")
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="CASCADE"), nullable=False, comment="Booked schedule")
    bus_id = Column(Integer, ForeignKey("buses.id", ondelete="CASCADE"), nullable=False, comment="Booked bus")
    seat_number = Column(String(32), nullable=True, comment="Reserved seat number")
    status = Column(SQLEnum(BookingStatusEnum), nullable=False, default=BookingStatusEnum.PENDING, comment="Booking status")
    booking_date = Column(DateTime, server_default=func.now(), comment="When booking was made")
    journey_date = Column(Date, nullable=False, comment="Actual journey date")
    notes = Column(Text, nullable=True, comment="Booking notes or special requests")
    created_at = Column(DateTime, server_default=func.now(), comment="Record creation time")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="Last update time")
    
    # Relationships
    user = relationship("User", back_populates="bookings")
    schedule = relationship("Schedule", back_populates="bookings")
    bus = relationship("Bus", back_populates="bookings")
    
    def __repr__(self) -> str:
        return f"<Booking(id={self.id}, user_id={self.user_id}, status={self.status})>"
