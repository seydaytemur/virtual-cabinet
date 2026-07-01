from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas.device import DeviceCreate, DeviceOut, DeviceUpdate
from schemas.user import UserCreate, UserOut, UserUpdate
from services import device_service, user_service

router = APIRouter(prefix="/api/admin", tags=["admin"])


# --- Cihaz Yönetimi ---

@router.get("/devices", response_model=list[DeviceOut])
def list_devices(db: Session = Depends(get_db)):
    return device_service.get_all_devices(db)


@router.post("/devices", response_model=DeviceOut)
def create_device(data: DeviceCreate, db: Session = Depends(get_db)):
    return device_service.create_device(data, db)


@router.put("/devices/{device_id}", response_model=DeviceOut)
def update_device(device_id: int, data: DeviceUpdate, db: Session = Depends(get_db)):
    device = device_service.update_device(device_id, data, db)
    if not device:
        raise HTTPException(status_code=404, detail="Cihaz bulunamadı.")
    return device


@router.delete("/devices/{device_id}")
def deactivate_device(device_id: int, db: Session = Depends(get_db)):
    success = device_service.deactivate_device(device_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Cihaz bulunamadı.")
    return {"message": "Cihaz pasife alındı."}


@router.post("/devices/{device_id}/reactivate")
def reactivate_device(device_id: int, db: Session = Depends(get_db)):
    success = device_service.reactivate_device(device_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Cihaz bulunamadı.")
    return {"message": "Cihaz aktife alındı."}


# --- Kullanıcı Yönetimi ---

@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return user_service.get_all_users(db)


@router.post("/users", response_model=UserOut)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(data, db)


@router.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    user = user_service.update_user(user_id, data, db)
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
    return user


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    success = user_service.delete_user(user_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
    return {"message": "Kullanıcı pasife alındı."}


@router.post("/users/{user_id}/reactivate")
def reactivate_user(user_id: int, db: Session = Depends(get_db)):
    success = user_service.reactivate_user(user_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
    return {"message": "Kullanıcı aktife alındı."}
