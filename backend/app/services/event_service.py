from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.event import Event, EventStatus
from app.models.booking import Booking, BookingStatus
from app.schemas.event import EventCreate, EventFields, EventUpdate


def list_events(
    db: Session, *, q: str | None = None, city: str | None = None,
    date_from: datetime | None = None, date_to: datetime | None = None,
    min_price: Decimal | None = None, max_price: Decimal | None = None,
    page: int = 1, page_size: int = 20,
) -> tuple[list[Event], int]:
    query = db.query(Event).filter(
        Event.status == EventStatus.SCHEDULED,
        Event.start_datetime > datetime.now(timezone.utc),
    )
    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(or_(Event.title.ilike(pattern), Event.description.ilike(pattern), Event.venue.ilike(pattern)))
    if city:
        query = query.filter(Event.city.ilike(city.strip()))
    if date_from:
        query = query.filter(Event.start_datetime >= date_from)
    if date_to:
        query = query.filter(Event.start_datetime <= date_to)
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)
    total = query.with_entities(func.count(Event.id)).scalar() or 0
    items = query.order_by(Event.start_datetime).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def list_all_events(db: Session, page: int = 1, page_size: int = 100) -> tuple[list[Event], int]:
    query = db.query(Event)
    total = query.with_entities(func.count(Event.id)).scalar() or 0
    items = query.order_by(Event.start_datetime.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_public_event(db: Session, event_id: int) -> Event:
    event = db.query(Event).filter(
        Event.id == event_id,
        Event.status == EventStatus.SCHEDULED,
        Event.start_datetime > datetime.now(timezone.utc),
    ).first()
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


def create_event(db: Session, data: EventCreate, creator_id: int) -> Event:
    event = Event(**data.model_dump(), available_seats=data.total_seats, created_by=creator_id)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def update_event(db: Session, event: Event, changes: EventUpdate) -> Event:
    updated = {**{key: getattr(event, key) for key in EventFields.model_fields}, **changes.model_dump(exclude_unset=True)}
    for key in ("start_datetime", "end_datetime", "booking_start_datetime", "booking_end_datetime"):
        value = updated[key]
        if value.tzinfo is None:
            updated[key] = value.replace(tzinfo=timezone.utc)
    try:
        EventFields.model_validate(updated)
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=error.errors()) from error
    if "total_seats" in changes.model_fields_set:
        sold = event.total_seats - event.available_seats
        if changes.total_seats is None or changes.total_seats < sold:
            raise HTTPException(status_code=409, detail="Total seats cannot be lower than tickets already sold")
        event.available_seats = changes.total_seats - sold
    for key, value in changes.model_dump(exclude_unset=True).items():
        if key != "total_seats":
            setattr(event, key, value)
    db.commit()
    db.refresh(event)
    return event


def add_event_seats(db: Session, event: Event, seats: int) -> Event:
    if event.total_seats + seats > 1_000_000:
        raise HTTPException(status_code=422, detail="An event cannot have more than 1,000,000 seats")
    event.total_seats += seats
    event.available_seats += seats
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event: Event) -> None:
    active_booking = db.query(Booking.id).filter(
        Booking.event_id == event.id,
        Booking.status == BookingStatus.CONFIRMED,
    ).first()
    if active_booking:
        raise HTTPException(status_code=409, detail="Events with active bookings cannot be deleted")
    historical_booking = db.query(Booking.id).filter(Booking.event_id == event.id).first()
    if historical_booking:
        event.status = EventStatus.CANCELLED
        db.commit()
        return
    db.delete(event)
    db.commit()
