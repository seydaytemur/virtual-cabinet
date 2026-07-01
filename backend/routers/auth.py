from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas.session import (
    ActiveSessionResponse,
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
)
from services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    return auth_service.login(request, db)


@router.post("/logout", response_model=LogoutResponse)
def logout(request: LogoutRequest, db: Session = Depends(get_db)):
    return auth_service.logout(request, db)


@router.get("/session/{device_serial}", response_model=ActiveSessionResponse)
def get_active_session(device_serial: str, db: Session = Depends(get_db)):
    return auth_service.get_active_session(device_serial, db)
