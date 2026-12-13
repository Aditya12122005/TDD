from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database import get_db
from app.models.booking import Booking, BookingStatus
from app.models.event import Event, EventStatus
from app.models.user import User
from app.schemas.analytics import AnalyticsOverview

router = APIRouter(prefix="/api/analytics", tags=["Admin analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
def overview(_admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    confirmed = Booking.status == BookingStatus.CONFIRMED
    now = datetime.now(timezone.utc)
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_events = db.query(func.count(Event.id)).scalar() or 0
    total_bookings = db.query(func.count(Booking.id)).scalar() or 0
    tickets_sold = db.query(func.coalesce(func.sum(Booking.quantity), 0)).filter(confirmed).scalar() or 0
    revenue = db.query(func.coalesce(func.sum(Booking.total_price), 0)).filter(confirmed).scalar() or Decimal("0.00")
    available_seats = db.query(func.coalesce(func.sum(Event.available_seats), 0)).filter(
        Event.status == EventStatus.SCHEDULED,
        Event.start_datetime > now,
    ).scalar() or 0

    popularity_rows = (
        db.query(
            Event.id,
            Event.title,
            func.sum(Booking.quantity).label("tickets_sold"),
            func.sum(Booking.total_price).label("revenue"),
        )
        .join(Booking, Booking.event_id == Event.id)
        .filter(confirmed)
        .group_by(Event.id, Event.title)
        .order_by(func.sum(Booking.quantity).desc())
        .limit(5)
        .all()
    )

    since = now - timedelta(days=29)
    day = func.date(Booking.created_at)
    trend_rows = (
        db.query(
            day.label("date"),
            func.count(Booking.id).label("bookings"),
            func.sum(Booking.quantity).label("tickets_sold"),
            func.sum(Booking.total_price).label("revenue"),
        )
        .filter(confirmed, Booking.created_at >= since)
        .group_by(day)
        .order_by(day)
        .all()
    )
    return {
        "total_users": total_users,
        "total_events": total_events,
        "total_bookings": total_bookings,
        "tickets_sold": int(tickets_sold),
        "available_seats": int(available_seats),
        "revenue": revenue,
        "popular_events": [
            {"event_id": row.id, "title": row.title, "tickets_sold": int(row.tickets_sold), "revenue": row.revenue}
            for row in popularity_rows
        ],
        "booking_trends": [
            {"date": row.date, "bookings": int(row.bookings), "tickets_sold": int(row.tickets_sold), "revenue": row.revenue}
            for row in trend_rows
        ],
    }
