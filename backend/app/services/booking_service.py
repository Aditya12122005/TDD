import secrets
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models.booking import Booking, BookingStatus
from app.models.event import Event, EventStatus


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def create_booking(db: Session, user_id: int, event_id: int, quantity: int) -> Booking:
    now = datetime.now(timezone.utc)
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.status != EventStatus.SCHEDULED or _utc(event.start_datetime) <= now:
        raise HTTPException(status_code=409, detail="Event is not available for booking")
    if not (_utc(event.booking_start_datetime) <= now <= _utc(event.booking_end_datetime)):
        raise HTTPException(status_code=409, detail="Booking window is closed")

    # A conditional database update serializes competing reservations, including on
    # databases that do not support SELECT FOR UPDATE (such as the SQLite test DB).
    reserved = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.available_seats >= quantity,
            Event.status == EventStatus.SCHEDULED,
            Event.start_datetime > now,
            Event.booking_start_datetime <= now,
            Event.booking_end_datetime >= now,
        )
        .values(available_seats=Event.available_seats - quantity)
        .execution_options(synchronize_session=False)
    )
    if reserved.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="Not enough seats are available")

    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        quantity=quantity,
        total_price=(Decimal(event.ticket_price) * quantity).quantize(Decimal("0.01")),
        booking_reference=secrets.token_hex(12).upper(),
        status=BookingStatus.CONFIRMED,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_booking(db: Session, booking_id: int) -> Booking:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


def list_user_bookings(db: Session, user_id: int) -> list[Booking]:
    return db.query(Booking).filter(Booking.user_id == user_id).order_by(Booking.created_at.desc()).all()


def list_all_bookings(db: Session) -> list[Booking]:
    return db.query(Booking).order_by(Booking.created_at.desc()).all()


def cancel_booking(db: Session, booking: Booking, user_id: int) -> None:
    if booking.user_id != user_id:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status != BookingStatus.CONFIRMED:
        raise HTTPException(status_code=409, detail="Booking is already cancelled")
    event = db.query(Event).filter(Event.id == booking.event_id).first()
    if event is None or _utc(event.start_datetime) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="This booking can no longer be cancelled")

    now = datetime.now(timezone.utc)
    cancelled = db.execute(
        update(Booking)
        .where(Booking.id == booking.id, Booking.user_id == user_id, Booking.status == BookingStatus.CONFIRMED)
        .values(status=BookingStatus.CANCELLED, cancelled_at=now)
        .execution_options(synchronize_session=False)
    )
    if cancelled.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="Booking is already cancelled")
    db.execute(
        update(Event)
        .where(Event.id == event.id)
        .values(available_seats=Event.available_seats + booking.quantity)
        .execution_options(synchronize_session=False)
    )
    db.commit()
