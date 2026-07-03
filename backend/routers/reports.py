import csv
import io
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from database import get_db
from models.session import Session as DeviceSession
from schemas.session import PaginatedSessions, SessionOut

router = APIRouter(prefix="/api/reports", tags=["reports"])


def _build_session_out(s: DeviceSession) -> SessionOut:
    duration = None
    if s.checked_in_at:
        delta = s.checked_in_at - s.checked_out_at
        duration = int(delta.total_seconds() / 60)
    return SessionOut(
        id=s.id,
        device_serial=s.device.serial_number,
        device_label=s.device.label,
        user_full_name=s.user.full_name,
        userid=s.user.userid,
        checked_out_at=s.checked_out_at,
        checked_in_at=s.checked_in_at,
        checkout_type=s.checkout_type,
        checkin_type=s.checkin_type,
        duration_minutes=duration,
    )


def _sessions_query(db: Session, from_dt: datetime, to_dt: datetime):
    # SQLite naive datetime saklar, timezone bilgisini strip ediyoruz
    from_naive = from_dt.replace(tzinfo=None)
    to_naive = to_dt.replace(tzinfo=None)
    return (
        db.query(DeviceSession)
        .filter(DeviceSession.checked_out_at >= from_naive)
        .filter(DeviceSession.checked_out_at <= to_naive)
        .order_by(DeviceSession.checked_out_at.desc())
    )


@router.get("/sessions", response_model=PaginatedSessions)
def get_sessions(
    from_date: datetime = Query(..., alias="from"),
    to_date: datetime = Query(..., alias="to"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = _sessions_query(db, from_date, to_date)
    total = query.count()
    sessions = query.offset((page - 1) * page_size).limit(page_size).all()
    return PaginatedSessions(
        items=[_build_session_out(s) for s in sessions],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/export")
def export_sessions(
    from_date: datetime = Query(..., alias="from"),
    to_date: datetime = Query(..., alias="to"),
    db: Session = Depends(get_db),
):
    sessions = _sessions_query(db, from_date, to_date).all()
    rows = [_build_session_out(s) for s in sessions]

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Cihaz Seri No", "Cihaz Etiketi", "Kullanıcı Adı",
        "Kullanıcı ID", "Alış Zamanı", "İade Zamanı",
        "Çıkış Tipi", "Giriş Tipi", "Süre (dk)"
    ])
    for r in rows:
        writer.writerow([
            r.id, r.device_serial, r.device_label or "", r.user_full_name,
            r.userid, r.checked_out_at, r.checked_in_at or "",
            r.checkout_type, r.checkin_type or "", r.duration_minutes or ""
        ])

    output.seek(0)
    filename = f"rapor_{from_date.date()}_{to_date.date()}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
