from pydantic import BaseModel, field_serializer
from typing import Optional, Union
from datetime import datetime, date, time


# ===== User Schemas =====
class UserBase(BaseModel):
    username: str
    role: str = "student"


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    token: str
    role: str
    username: str


# ===== Bus Schemas =====
class BusBase(BaseModel):
    code: str
    plate_number: str
    capacity: int = 40
    status: str = "active"


class BusCreate(BusBase):
    pass


class BusUpdate(BaseModel):
    code: Optional[str] = None
    plate_number: Optional[str] = None
    capacity: Optional[int] = None
    status: Optional[str] = None


class BusResponse(BusBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ===== Driver Schemas =====
class DriverBase(BaseModel):
    full_name: str
    phone: str
    license_number: Optional[str] = None
    status: str = "active"


class DriverCreate(DriverBase):
    pass


class DriverUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    license_number: Optional[str] = None
    status: Optional[str] = None


class DriverResponse(DriverBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ===== Route Schemas =====
class RouteBase(BaseModel):
    name: str
    origin: str
    destination: str
    distance_km: Optional[float] = None


class RouteCreate(RouteBase):
    pass


class RouteUpdate(BaseModel):
    name: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    distance_km: Optional[float] = None


class RouteResponse(RouteBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ===== Schedule Schemas =====
class ScheduleBase(BaseModel):
    route_id: int
    bus_id: int
    driver_id: int
    day_of_week: Union[str, int]
    departure_time: Union[time, str]
    arrival_time: Union[time, str]
    effective_from: Union[date, str]
    effective_to: Optional[Union[date, str]] = None


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    route_id: Optional[int] = None
    bus_id: Optional[int] = None
    driver_id: Optional[int] = None
    day_of_week: Optional[Union[str, int]] = None
    departure_time: Optional[Union[time, str]] = None
    arrival_time: Optional[Union[time, str]] = None
    effective_from: Optional[Union[date, str]] = None
    effective_to: Optional[Union[date, str]] = None


class ScheduleResponse(ScheduleBase):
    id: int
    created_at: datetime
    updated_at: datetime

    @field_serializer('departure_time', 'arrival_time', 'effective_from', 'effective_to', mode='plain')
    def serialize_time_date(self, value):
        if value is None:
            return None
        if isinstance(value, (time, date)):
            return value.isoformat()
        return str(value)

    class Config:
        from_attributes = True


class ScheduleDetailResponse(BaseModel):
    id: int
    route_id: int
    bus_id: int
    driver_id: int
    day_of_week: Union[str, int]
    departure_time: Union[time, str]
    arrival_time: Union[time, str]
    effective_from: Union[date, str]
    effective_to: Optional[Union[date, str]] = None
    route_name: str
    origin: str
    destination: str
    bus_code: str
    plate_number: str
    driver_name: str
    phone: str
    created_at: datetime
    updated_at: datetime

    @field_serializer('departure_time', 'arrival_time', 'effective_from', 'effective_to', mode='plain')
    def serialize_time_date(self, value):
        if value is None:
            return None
        if isinstance(value, (time, date)):
            return value.isoformat()
        return str(value)

    class Config:
        from_attributes = True


# ===== Search Response =====
class SearchResult(BaseModel):
    schedules: list


# ===== Prediction Response =====
class PredictionResponse(BaseModel):
    mode: str
    schedule_id: Optional[int] = None
    predicted_departure_time: Optional[str] = None
    predicted_arrival_time: Optional[str] = None
