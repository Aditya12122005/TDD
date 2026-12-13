from datetime import datetime, timedelta, timezone
from decimal import Decimal

from jose import jwt

from app.core.config import settings
from app.models.booking import Booking, BookingStatus
from app.models.event import Event, EventStatus
from app.models.user import User, UserRole


def headers_for(user):
    token = jwt.encode({"sub": str(user.id), "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


def test_analytics_requires_admin(client, db_session):
    customer = User(full_name="Customer", email="analytics-customer@example.com", hashed_password="unused")
    db_session.add(customer)
    db_session.commit()
    response = client.get("/api/analytics/overview", headers=headers_for(customer))
    assert response.status_code == 403


def test_admin_analytics_uses_database_totals(client, db_session):
    admin = User(full_name="Admin", email="analytics-admin@example.com", hashed_password="unused", role=UserRole.ADMIN)
    customer = User(full_name="Buyer", email="analytics-buyer@example.com", hashed_password="unused")
    db_session.add_all([admin, customer])
    db_session.commit()
    starts = datetime.now(timezone.utc) + timedelta(days=8)
    event = Event(
        title="Analytics Concert", description="Live music", venue="Arena", city="Pune",
        start_datetime=starts, end_datetime=starts + timedelta(hours=2),
        booking_start_datetime=starts - timedelta(days=4), booking_end_datetime=starts - timedelta(days=1),
        ticket_price=Decimal("300.00"), total_seats=20, available_seats=16, created_by=admin.id,
        status=EventStatus.SCHEDULED,
    )
    db_session.add(event)
    db_session.commit()
    db_session.add_all([
        Booking(user_id=customer.id, event_id=event.id, quantity=3, total_price=Decimal("900.00"), booking_reference="ANALYTICS0001", status=BookingStatus.CONFIRMED),
        Booking(user_id=customer.id, event_id=event.id, quantity=1, total_price=Decimal("300.00"), booking_reference="ANALYTICS0002", status=BookingStatus.CANCELLED),
    ])
    db_session.commit()

    response = client.get("/api/analytics/overview", headers=headers_for(admin))

    assert response.status_code == 200
    data = response.json()
    assert data["total_users"] == 2
    assert data["total_events"] == 1
    assert data["total_bookings"] == 2
    assert data["tickets_sold"] == 3
    assert data["available_seats"] == 16
    assert Decimal(data["revenue"]) == Decimal("900.00")
    assert data["popular_events"][0]["title"] == "Analytics Concert"
