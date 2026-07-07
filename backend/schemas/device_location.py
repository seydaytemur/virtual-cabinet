from datetime import datetime

from pydantic import BaseModel


class LocationPoint(BaseModel):
    latitude: float
    longitude: float
    recorded_at: datetime


class DeviceLocationBatchRequest(BaseModel):
    serial_number: str
    locations: list[LocationPoint]


class DeviceLocationOut(BaseModel):
    device_id: int
    serial_number: str
    label: str | None
    latitude: float
    longitude: float
    recorded_at: datetime
