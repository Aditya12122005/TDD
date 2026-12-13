from datetime import datetime, timedelta, timezone

from jose import jwt

from app.core.config import settings
from app.models.user import User, UserRole


def admin_headers(db_session):
    admin = User(full_name="Admin", email="events-admin@example.com", hashed_password="unused", role=UserRole.ADMIN)
    db_session.add(admin)
    db_session.commit()
    token = jwt.encode({"sub": str(admin.id), "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


def event_payload(**overrides):
    now = datetime.now(timezone.utc)
    payload = {
        "title": "Summer Jazz Night", "description": "Live music under the stars.",
        "venue": "Riverside Hall", "city": "Pune",
        "start_datetime": (now + timedelta(days=20)).isoformat(),
        "end_datetime": (now + timedelta(days=20, hours=3)).isoformat(),
        "booking_start_datetime": (now - timedelta(days=1)).isoformat(),
        "booking_end_datetime": (now + timedelta(days=19)).isoformat(),
        "ticket_price": "1200.00", "total_seats": 120,
    }
    return payload | overrides


def test_admin_creates_event_and_public_can_view_it(client, db_session):
    headers = admin_headers(db_session)
    created = client.post("/api/events/", json=event_payload(), headers=headers)
    assert created.status_code == 201
    assert created.json()["available_seats"] == 120
    assert created.json()["created_by"] == 1
    event_id = created.json()["id"]
    assert client.get(f"/api/events/{event_id}").status_code == 200


def test_customer_cannot_create_event(client):
    response = client.post("/api/events/", json=event_payload())
    assert response.status_code == 401


def test_authenticated_customer_cannot_manage_events(client, db_session):
    customer = User(full_name="Customer", email="event-customer@example.com", hashed_password="unused")
    db_session.add(customer)
    db_session.commit()
    token = jwt.encode({"sub": str(customer.id), "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    response = client.post("/api/events/", json=event_payload(), headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_public_event_list_supports_search_filters_and_pagination(client, db_session):
    headers = admin_headers(db_session)
    client.post("/api/events/", json=event_payload(), headers=headers)
    client.post("/api/events/", json=event_payload(title="Rock Festival", city="Mumbai"), headers=headers)
    response = client.get("/api/events/search?q=jazz&city=Pune&limit=1")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["title"] == "Summer Jazz Night"


def test_admin_updates_deletes_and_adds_seats(client, db_session):
    headers = admin_headers(db_session)
    event = client.post("/api/events/", json=event_payload(), headers=headers).json()
    event_id = event["id"]
    updated = client.put(f"/api/events/{event_id}", json={"title": "Jazz at Dusk"}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["title"] == "Jazz at Dusk"
    seats = client.post(f"/api/events/{event_id}/seats", json={"seats": 10}, headers=headers)
    assert seats.status_code == 200
    assert seats.json()["total_seats"] == 130
    assert seats.json()["available_seats"] == 130
    deleted = client.delete(f"/api/events/{event_id}", headers=headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/events/{event_id}").status_code == 404


def test_admin_can_manage_cancelled_events(client, db_session):
    headers = admin_headers(db_session)
    created = client.post("/api/events/", json=event_payload(), headers=headers)
    assert created.status_code == 201
    event_id = created.json()["id"]
    assert client.put(f"/api/events/{event_id}", json={"status": "cancelled"}, headers=headers).status_code == 200
    assert client.get("/api/events/manage", headers=headers).json()["total"] == 1
    assert client.get(f"/api/events/manage/{event_id}", headers=headers).status_code == 200
    assert client.get(f"/api/events/manage/{event_id}").status_code == 401


def test_event_validation_rejects_bad_dates_and_price(client, db_session):
    headers = admin_headers(db_session)
    invalid = event_payload(ticket_price="-1", end_datetime=(datetime.now(timezone.utc) + timedelta(days=19)).isoformat())
    response = client.post("/api/events/", json=invalid, headers=headers)
    assert response.status_code == 422


def test_event_with_active_booking_cannot_be_deleted(client, db_session):
    admin = admin_headers(db_session)
    event_id = client.post("/api/events/", json=event_payload(), headers=admin).json()["id"]
    customer = User(full_name="Buyer", email="delete-buyer@example.com", hashed_password="unused")
    db_session.add(customer)
    db_session.commit()
    token = jwt.encode({"sub": str(customer.id), "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    booking = client.post("/api/bookings/", headers={"Authorization": f"Bearer {token}"}, json={"event_id": event_id, "quantity": 1})
    assert booking.status_code == 201
    assert client.delete(f"/api/events/{event_id}", headers=admin).status_code == 409
