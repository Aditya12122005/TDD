"""Interactively provision the first administrator on a trusted host."""
from getpass import getpass
from pydantic import EmailStr, TypeAdapter, ValidationError

from app.database import SessionLocal
from app.services.admin_service import provision_initial_admin


def main() -> None:
    full_name = input("Administrator name: ").strip()
    email = input("Administrator email: ").strip().lower()
    password = getpass("Administrator password (hidden): ")
    confirmation = getpass("Confirm password: ")
    try:
        TypeAdapter(EmailStr).validate_python(email)
    except ValidationError as error:
        raise SystemExit("Enter a valid email address.") from error
    if not full_name or len(password) < 8 or password != confirmation:
        raise SystemExit("A name and matching password of at least 8 characters are required.")

    db = SessionLocal()
    try:
        admin = provision_initial_admin(db, full_name, email, password)
        if admin is None:
            raise SystemExit("An administrator already exists or this email is already registered.")
        print(f"Initial administrator created: {admin.email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
