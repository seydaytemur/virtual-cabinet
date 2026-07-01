from sqlalchemy.orm import Session

from models.device import Device, DeviceStatus
from models.session import CheckType, Session as DeviceSession
from models.user import User
from schemas.session import (
    ActiveSessionResponse,
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
)

import bcrypt


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def login(request: LoginRequest, db: Session) -> LoginResponse:
    device = db.query(Device).filter(Device.serial_number == request.device_serial).first()
    if not device:
        return LoginResponse(success=False, message="Bu cihaz sistemde kayıtlı değil.")
    if device.status == DeviceStatus.INACTIVE:
        return LoginResponse(success=False, message="Bu cihaz pasif durumda.")

    # Cihazda zaten açık oturum var mı?
    active = (
        db.query(DeviceSession)
        .filter(
            DeviceSession.device_id == device.id,
            DeviceSession.checked_in_at == None,  # noqa: E711
        )
        .first()
    )
    if active:
        return LoginResponse(success=False, message="Bu cihazda zaten açık bir oturum var.")

    user = db.query(User).filter(User.userid == request.userid, User.is_active == True).first()  # noqa: E712
    if not user or not verify_password(request.password, user.password_hash):
        return LoginResponse(success=False, message="Kullanıcı adı veya şifre hatalı.")

    from datetime import datetime
    session = DeviceSession(
        device_id=device.id,
        user_id=user.id,
        checkout_type=CheckType.MANUAL,
        checked_out_at=datetime.now(),
    )
    device.status = DeviceStatus.OUT
    db.add(session)
    db.commit()
    db.refresh(session)

    return LoginResponse(
        success=True,
        message="Giriş başarılı.",
        session_id=session.id,
        user_full_name=user.full_name,
    )


def logout(request: LogoutRequest, db: Session) -> LogoutResponse:
    device = db.query(Device).filter(Device.serial_number == request.device_serial).first()
    if not device:
        return LogoutResponse(success=False, message="Cihaz bulunamadı.")

    active = (
        db.query(DeviceSession)
        .filter(
            DeviceSession.device_id == device.id,
            DeviceSession.checked_in_at == None,  # noqa: E711
        )
        .first()
    )
    if not active:
        return LogoutResponse(success=False, message="Bu cihazda açık oturum yok.")

    from datetime import datetime
    active.checked_in_at = datetime.now()
    active.checkin_type = request.checkin_type
    device.status = DeviceStatus.CHARGING
    db.commit()

    return LogoutResponse(success=True, message="Çıkış başarılı.")


def get_active_session(device_serial: str, db: Session) -> ActiveSessionResponse:
    device = db.query(Device).filter(Device.serial_number == device_serial).first()
    if not device:
        return ActiveSessionResponse(has_active_session=False)

    active = (
        db.query(DeviceSession)
        .filter(
            DeviceSession.device_id == device.id,
            DeviceSession.checked_in_at == None,  # noqa: E711
        )
        .first()
    )
    if not active:
        return ActiveSessionResponse(has_active_session=False)

    return ActiveSessionResponse(
        has_active_session=True,
        user_full_name=active.user.full_name,
        checked_out_at=active.checked_out_at,
        session_id=active.id,
    )
