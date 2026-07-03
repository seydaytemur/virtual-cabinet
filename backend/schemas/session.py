from datetime import datetime

from pydantic import BaseModel

from models.session import CheckType


class LoginRequest(BaseModel):
    userid: str
    password: str
    device_serial: str


class LoginResponse(BaseModel):
    success: bool
    message: str
    session_id: int | None = None
    user_full_name: str | None = None


class LogoutRequest(BaseModel):
    device_serial: str
    checkin_type: CheckType = CheckType.MANUAL


class LogoutResponse(BaseModel):
    success: bool
    message: str


class ActiveSessionResponse(BaseModel):
    has_active_session: bool
    user_full_name: str | None = None
    checked_out_at: datetime | None = None
    session_id: int | None = None


class SessionOut(BaseModel):
    id: int
    device_serial: str
    device_label: str | None
    user_full_name: str
    userid: str
    checked_out_at: datetime
    checked_in_at: datetime | None
    checkout_type: CheckType
    checkin_type: CheckType | None
    duration_minutes: int | None = None

    model_config = {"from_attributes": True}


class PaginatedSessions(BaseModel):
    items: list[SessionOut]
    total: int
    page: int
    page_size: int
