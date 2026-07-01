from datetime import datetime

from pydantic import BaseModel


class UserCreate(BaseModel):
    userid: str
    password: str
    full_name: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    password: str | None = None
    is_active: bool | None = None


class UserOut(BaseModel):
    id: int
    userid: str
    full_name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
