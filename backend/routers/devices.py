from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas.device import DeviceRegisterRequest, DeviceRegisterResponse
from schemas.device_location import DeviceLocationBatchRequest, DeviceLocationOut
from services import device_service, location_service

router = APIRouter(prefix="/api/devices", tags=["devices"])


@router.post("/heartbeat")
def heartbeat(request: DeviceRegisterRequest, db: Session = Depends(get_db)):
    return device_service.heartbeat(request.serial_number, db)


@router.post("/register", response_model=DeviceRegisterResponse)
def register_device(request: DeviceRegisterRequest, db: Session = Depends(get_db)):
    return device_service.register_device(request, db)


@router.get("/status")
def get_device_status(db: Session = Depends(get_db)):
    return device_service.get_device_status(db)


@router.post("/unplugged")
def device_unplugged(request: DeviceRegisterRequest, db: Session = Depends(get_db)):
    return device_service.set_device_out(request.serial_number, db)


@router.post("/locations")
def add_locations(request: DeviceLocationBatchRequest, db: Session = Depends(get_db)):
    return location_service.add_locations(request, db)


@router.get("/locations/latest", response_model=list[DeviceLocationOut])
def get_latest_locations(db: Session = Depends(get_db)):
    return location_service.get_latest_locations(db)
