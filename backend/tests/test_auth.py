from datetime import datetime, timedelta, timezone

from jose import jwt

from app.core.config import settings
from app.core.security import get_current_admin
from app.models.user import User, UserRole


def test_register_user_successfully(client):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": "testuser@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "testuser@example.com"
    assert response.json()["role"] == "customer"
    assert "hashed_password" not in response.json()


def test_register_user_with_duplicate_email(client):
    payload = {
        "full_name": "Duplicate User",
        "email": "duplicate@example.com",
        "password": "StrongPassword123!"
    }

    first_response = client.post("/api/auth/register", json=payload)
    second_response = client.post("/api/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409

def test_login_successfully(client):
    registration = client.post(
        "/api/auth/register",
        json={
            "full_name": "Login User",
            "email": "login@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert registration.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "login@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_with_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Login User",
            "email": "wrongpass@example.com",
            "password": "StrongPassword123!"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401

def test_access_profile_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_access_profile_with_valid_token(client):
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Protected User",
            "email": "protected@example.com",
            "password": "StrongPassword123!"
        }
    )

    login = client.post(
        "/api/auth/login",
        json={
            "email": "protected@example.com",
            "password": "StrongPassword123!"
        }
    )

    token = login.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "protected@example.com"


def test_access_profile_with_invalid_token(client):
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
def _signed_token(subject, *, expires_at=None):
    claims = {"sub": subject, "exp": expires_at or datetime.now(timezone.utc) + timedelta(minutes=5)}
    return jwt.encode(claims, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def test_profile_response_has_stable_safe_fields(client):
    client.post("/api/auth/register", json={
        "full_name": "Profile User", "email": "profile@example.com", "password": "StrongPassword123!"
    })
    token = client.post("/api/auth/login", json={
        "email": "profile@example.com", "password": "StrongPassword123!"
    }).json()["access_token"]

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert set(response.json()) == {"id", "full_name", "email", "role"}
    assert "hashed_password" not in response.json()


def test_expired_token_is_rejected(client):
    token = _signed_token("1", expires_at=datetime.now(timezone.utc) - timedelta(seconds=1))
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_malformed_jwt_subject_is_rejected(client):
    token = _signed_token("not-an-integer")
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_inactive_user_is_rejected(client, db_session):
    from app.core.security import hash_password

    user = User(full_name="Inactive", email="inactive@example.com", hashed_password=hash_password("StrongPassword123!"), is_active=False)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = _signed_token(str(user.id))
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_customer_is_forbidden_from_admin_dependency(db_session):
    from fastapi import HTTPException

    customer = User(full_name="Customer", email="customer@example.com", hashed_password="unused", role=UserRole.CUSTOMER)
    db_session.add(customer)
    db_session.commit()
    try:
        get_current_admin(customer)
    except HTTPException as error:
        assert error.status_code == 403
    else:
        raise AssertionError("Customer unexpectedly passed admin authorization")


def test_admin_passes_admin_dependency(db_session):
    admin = User(full_name="Admin", email="admin@example.com", hashed_password="unused", role=UserRole.ADMIN)
    db_session.add(admin)
    db_session.commit()
    assert get_current_admin(admin) is admin


def test_public_registration_cannot_assign_admin_role(client):
    response = client.post("/api/auth/register", json={
        "full_name": "Attempted Admin", "email": "attempt@example.com",
        "password": "StrongPassword123!", "role": "admin"
    })
    assert response.status_code == 201
    assert response.json()["role"] == "customer"


def test_admin_provisioning_is_single_use(db_session):
    from app.services.admin_service import provision_initial_admin
    first = provision_initial_admin(db_session, "Owner", "owner@example.com", "StrongPassword123!")
    assert first.role is UserRole.ADMIN
    assert provision_initial_admin(db_session, "Second", "second@example.com", "StrongPassword123!") is None
