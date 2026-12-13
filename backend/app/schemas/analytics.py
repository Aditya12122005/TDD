from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class PopularEvent(BaseModel):
    event_id: int
    title: str
    tickets_sold: int
    revenue: Decimal


class BookingTrend(BaseModel):
    date: date
    bookings: int
    tickets_sold: int
    revenue: Decimal


class AnalyticsOverview(BaseModel):
    total_users: int
    total_events: int
    total_bookings: int
    tickets_sold: int
    available_seats: int
    revenue: Decimal
    popular_events: list[PopularEvent]
    booking_trends: list[BookingTrend]
