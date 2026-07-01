import bcrypt
from sqlalchemy.orm import Session

from models.user import User
from schemas.user import UserCreate, UserOut, UserUpdate


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def get_all_users(db: Session) -> list[UserOut]:
    users = db.query(User).all()
    return [UserOut.model_validate(u) for u in users]


def create_user(data: UserCreate, db: Session) -> UserOut:
    user = User(
        userid=data.userid,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


def update_user(user_id: int, data: UserUpdate, db: Session) -> UserOut | None:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    if data.full_name is not None:
        user.full_name = data.full_name
    if data.password is not None:
        user.password_hash = hash_password(data.password)
    if data.is_active is not None:
        user.is_active = data.is_active
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


def delete_user(user_id: int, db: Session) -> bool:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    user.is_active = False
    db.commit()
    return True


def reactivate_user(user_id: int, db: Session) -> bool:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    user.is_active = True
    db.commit()
    return True
