from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from models.device import Device, DeviceStatus
from models.session import Session as DeviceSession
from schemas.device import (
    DeviceCreate,
    DeviceOut,
    DeviceRegisterRequest,
    DeviceRegisterResponse,
    DeviceUpdate,
)


def register_device(request: DeviceRegisterRequest, db: Session) -> DeviceRegisterResponse:
    import logging
    logging.warning(f"Register isteği geldi — seri no: '{request.serial_number}'")
    device = db.query(Device).filter(Device.serial_number == request.serial_number).first()
    if not device:
        return DeviceRegisterResponse(
            recognized=False,
            message="Bu cihaz sistemde kayıtlı değil. Admin ile iletişime geçin.",
        )
    if device.status == DeviceStatus.INACTIVE:
        return DeviceRegisterResponse(
            recognized=False,
            message="Bu cihaz pasif durumda. Admin ile iletişime geçin.",
        )
    return DeviceRegisterResponse(
        recognized=True,
        message="Cihaz tanındı.",
        device_id=device.id,
        label=device.label,
    )


def get_all_devices(db: Session) -> list[DeviceOut]:
    devices = db.query(Device).all()
    return [DeviceOut.model_validate(d) for d in devices]


def get_device_status(db: Session) -> list[dict]:
    devices = db.query(Device).all()
    result = []
    for device in devices:
        active_session = (
            db.query(DeviceSession)
            .filter(
                DeviceSession.device_id == device.id,
                DeviceSession.checked_in_at == None,  # noqa: E711
            )
            .first()
        )
        result.append({
            "id": device.id,
            "serial_number": device.serial_number,
            "label": device.label,
            "status": device.status,
            "assigned_user": active_session.user.full_name if active_session else None,
            "checked_out_at": active_session.checked_out_at if active_session else None,
        })
    return result


def create_device(data: DeviceCreate, db: Session) -> DeviceOut:
    device = Device(serial_number=data.serial_number, label=data.label)
    db.add(device)
    db.commit()
    db.refresh(device)
    return DeviceOut.model_validate(device)


def update_device(device_id: int, data: DeviceUpdate, db: Session) -> DeviceOut | None:
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        return None
    if data.label is not None:
        device.label = data.label
    if data.status is not None:
        device.status = data.status
    db.commit()
    db.refresh(device)
    return DeviceOut.model_validate(device)


def deactivate_device(device_id: int, db: Session) -> bool:
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        return False
    device.status = DeviceStatus.INACTIVE
    db.commit()
    return True


def heartbeat(serial_number: str, db: Session) -> dict:
    device = db.query(Device).filter(Device.serial_number == serial_number).first()
    if not device:
        return {"success": False, "message": "Cihaz bulunamadı"}
    device.last_heartbeat = datetime.now()
    # UNREACHABLE'dan geri dön — önceki statusu bilmiyoruz, OUT varsayıyoruz
    if device.status == DeviceStatus.UNREACHABLE:
        device.status = DeviceStatus.OUT
    db.commit()
    return {"success": True}


def check_unreachable_devices(db: Session):
    threshold = datetime.now() - timedelta(minutes=3)
    devices = db.query(Device).filter(
        Device.status == DeviceStatus.OUT,
        Device.last_heartbeat != None,  # noqa: E711
        Device.last_heartbeat < threshold,
    ).all()
    for device in devices:
        device.status = DeviceStatus.UNREACHABLE
    if devices:
        db.commit()


def set_device_out(serial_number: str, db: Session) -> dict:
    device = db.query(Device).filter(Device.serial_number == serial_number).first()
    if not device:
        return {"success": False, "message": "Cihaz bulunamadı"}
    if device.status == DeviceStatus.INACTIVE:
        return {"success": False, "message": "Cihaz pasif"}
    device.status = DeviceStatus.OUT
    db.commit()
    return {"success": True, "message": "Cihaz OUT durumuna alındı"}


def reactivate_device(device_id: int, db: Session) -> bool:
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        return False
    device.status = DeviceStatus.CHARGING
    db.commit()
    return True
