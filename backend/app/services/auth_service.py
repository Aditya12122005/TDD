from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.schemas.auth import RegisterRequest
from app.core.security import hash_password


def register_user(db: Session, user_data: RegisterRequest):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        return None

    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        role=UserRole.CUSTOMER
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

from app.schemas.auth import LoginRequest
from app.core.security import verify_password, create_access_token


def login_user(db: Session, user_data: LoginRequest):
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user or not verify_password(
        user_data.password,
        user.hashed_password
    ):
        return None

    if not user.is_active:
        return None

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role.value
        }
    )

    return access_token