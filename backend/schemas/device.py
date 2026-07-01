from datetime import datetime

from pydantic import BaseModel

from models.device import DeviceStatus


class DeviceRegisterRequest(BaseModel):
    serial_number: str


class DeviceRegisterResponse(BaseModel):
    recognized: bool
    message: str
    device_id: int | None = None
    label: str | None = None


class DeviceOut(BaseModel):
    id: int
    serial_number: str
    label: str | None
    status: DeviceStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class DeviceCreate(BaseModel):
    serial_number: str
    label: str | None = None


class DeviceUpdate(BaseModel):
    label: str | None = None
    status: DeviceStatus | None = None
