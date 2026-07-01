from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class CheckType(str, PyEnum):
    MANUAL = "MANUAL"
    AUTO = "AUTO"


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    checked_out_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    checked_in_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    checkout_type: Mapped[CheckType] = mapped_column(
        Enum(CheckType), default=CheckType.MANUAL, nullable=False
    )
    checkin_type: Mapped[CheckType | None] = mapped_column(
        Enum(CheckType), nullable=True
    )

    device = relationship("Device", lazy="joined")
    user = relationship("User", lazy="joined")
