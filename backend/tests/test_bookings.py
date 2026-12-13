from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

from jose import jwt

from app.core.config import settings
from app.models.user import User, UserRole
from app.models.event import Event
from app.services.booking_service import create_booking
from tests.conftest import TestingSessionLocal


def auth_headers(db_session, name, email, role=UserRole.CUSTOMER):
    user = User(full_name=name, email=email, hashed_password="unused", role=role)
    db_session.add(user)
    db_session.commit()
    token = jwt.encode({"sub": str(user.id), "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


def create_event(client, db_session, *, seats=5, booking_open=True):
    admin = auth_headers(db_session, "Admin", "booking-admin@example.com", UserRole.ADMIN)
    now = datetime.now(timezone.utc)
    starts = now + timedelta(days=4)
    opens = now - timedelta(days=1) if booking_open else now + timedelta(days=1)
    response = client.post("/api/events/", headers=admin, json={
        "title": "Booking Test Concert", "description": "A concert", "venue": "Arena", "city": "Pune",
        "start_datetime": starts.isoformat(), "end_datetime": (starts + timedelta(hours=3)).isoformat(),
        "booking_start_datetime": opens.isoformat(), "booking_end_datetime": (starts - timedelta(hours=1)).isoformat(),
        "ticket_price": "250.00", "total_seats": seats,
    })
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_customer_books_tickets_at_backend_price(client, db_session):
    event_id = create_event(client, db_session)
    customer = auth_headers(db_session, "Customer", "buyer@example.com")
    response = client.post("/api/bookings/", headers=customer, json={"event_id": event_id, "quantity": 2})
    assert response.status_code == 201
    booking = response.json()
    assert booking["total_price"] == "500.00"
    assert booking["status"] == "confirmed"
    assert booking["booking_reference"]
    assert client.get(f"/api/events/{event_id}").json()["available_seats"] == 3


def test_cancellation_restores_seats_and_cannot_repeat(client, db_session):
    event_id = create_event(client, db_session)
    customer = auth_headers(db_session, "Customer", "cancel@example.com")
    booking = client.post("/api/bookings/", headers=customer, json={"event_id": event_id, "quantity": 2}).json()
    assert client.delete(f"/api/bookings/{booking['id']}", headers=customer).status_code == 204
    assert client.delete(f"/api/bookings/{booking['id']}", headers=customer).status_code == 409
    assert client.get(f"/api/events/{event_id}").json()["available_seats"] == 5


def test_booking_ownership_and_admin_inspection(client, db_session):
    event_id = create_event(client, db_session)
    owner = auth_headers(db_session, "Owner", "owner@example.com")
    other = auth_headers(db_session, "Other", "other@example.com")
    admin = auth_headers(db_session, "Inspector", "inspector@example.com", UserRole.ADMIN)
    booking = client.post("/api/bookings/", headers=owner, json={"event_id": event_id, "quantity": 1}).json()
    assert client.get(f"/api/bookings/{booking['id']}", headers=other).status_code == 404
    assert client.get("/api/bookings/my-bookings", headers=owner).json()[0]["id"] == booking["id"]
    assert client.get("/api/bookings/", headers=admin).json()[0]["id"] == booking["id"]


def test_booking_requires_auth_and_valid_quantity(client, db_session):
    event_id = create_event(client, db_session)
    assert client.post("/api/bookings/", json={"event_id": event_id, "quantity": 1}).status_code == 401
    customer = auth_headers(db_session, "Customer", "invalid-quantity@example.com")
    assert client.post("/api/bookings/", headers=customer, json={"event_id": event_id, "quantity": 0}).status_code == 422
    assert client.post("/api/bookings/", headers=customer, json={"event_id": event_id, "quantity": 6}).status_code == 409


def test_customer_cannot_inspect_all_bookings(client, db_session):
    customer = auth_headers(db_session, "Customer", "not-admin@example.com")
    assert client.get("/api/bookings/", headers=customer).status_code == 403


def test_booking_window_is_enforced(client, db_session):
    event_id = create_event(client, db_session, booking_open=False)
    customer = auth_headers(db_session, "Customer", "window@example.com")
    response = client.post("/api/bookings/", headers=customer, json={"event_id": event_id, "quantity": 1})
    assert response.status_code == 409


def test_concurrent_requests_cannot_oversell_last_seats(client, db_session):
    event_id = create_event(client, db_session, seats=3)
    customers = [User(full_name=f"Concurrent {i}", email=f"concurrent-{i}@example.com", hashed_password="unused") for i in range(8)]
    db_session.add_all(customers)
    db_session.commit()
    user_ids = [user.id for user in customers]

    def attempt(user_id):
        session = TestingSessionLocal()
        try:
            create_booking(session, user_id, event_id, 1)
            return "booked"
        except Exception as error:
            from fastapi import HTTPException
            if isinstance(error, HTTPException) and error.status_code == 409:
                return "unavailable"
            raise
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(attempt, user_ids))

    assert results.count("booked") == 3
    assert results.count("unavailable") == 5
    event = db_session.query(Event).filter(Event.id == event_id).one()
    assert event.available_seats == 0
