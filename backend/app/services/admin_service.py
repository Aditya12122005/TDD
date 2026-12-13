from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.security import hash_password
from app.models.user import User, UserRole


def provision_initial_admin(
    db: Session, full_name: str, email: str, password: str
) -> User | None:
    """Create the first administrator from a trusted local management command."""
    if db.bind is not None and db.bind.dialect.name == "postgresql":
        # Serialize competing first-run commands until the transaction commits.
        db.execute(text("SELECT pg_advisory_xact_lock(814927301)"))
    if db.query(User).filter(User.role == UserRole.ADMIN).first():
        return None
    if db.query(User).filter(User.email == email).first():
        return None

    admin = User(
        full_name=full_name,
        email=email,
        hashed_password=hash_password(password),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin
