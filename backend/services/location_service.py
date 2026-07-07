from sqlalchemy import func
from sqlalchemy.orm import Session

from models.device import Device
from models.device_location import DeviceLocation
from schemas.device_location import DeviceLocationBatchRequest, DeviceLocationOut


def add_locations(request: DeviceLocationBatchRequest, db: Session) -> dict:
    device = db.query(Device).filter(Device.serial_number == request.serial_number).first()
    if not device:
        return {"success": False, "message": "Cihaz bulunamadı."}

    for point in request.locations:
        db.add(DeviceLocation(
            device_id=device.id,
            latitude=point.latitude,
            longitude=point.longitude,
            recorded_at=point.recorded_at,
        ))
    db.commit()
    return {"success": True, "saved": len(request.locations)}


def get_latest_locations(db: Session) -> list[DeviceLocationOut]:
    # Her cihaz için en güncel recorded_at'e sahip konum kaydı
    subquery = (
        db.query(
            DeviceLocation.device_id,
            func.max(DeviceLocation.recorded_at).label("max_recorded_at"),
        )
        .group_by(DeviceLocation.device_id)
        .subquery()
    )

    rows = (
        db.query(DeviceLocation, Device)
        .join(Device, Device.id == DeviceLocation.device_id)
        .join(
            subquery,
            (DeviceLocation.device_id == subquery.c.device_id)
            & (DeviceLocation.recorded_at == subquery.c.max_recorded_at),
        )
        .all()
    )

    return [
        DeviceLocationOut(
            device_id=device.id,
            serial_number=device.serial_number,
            label=device.label,
            latitude=loc.latitude,
            longitude=loc.longitude,
            recorded_at=loc.recorded_at,
        )
        for loc, device in rows
    ]
