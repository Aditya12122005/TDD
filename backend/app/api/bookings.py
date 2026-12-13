from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.booking import Booking
from app.models.user import User, UserRole
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    cancel_booking, create_booking, get_booking,
    list_all_bookings, list_user_bookings,
)

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_tickets(data: BookingCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=403, detail="Only customers can book tickets")
    return create_booking(db, user.id, data.event_id, data.quantity)


@router.get("/my-bookings", response_model=list[BookingResponse])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return list_user_bookings(db, user.id)


@router.get("/", response_model=list[BookingResponse])
def all_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return list_all_bookings(db)


@router.get("/{booking_id}", response_model=BookingResponse)
def booking_detail(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    booking = get_booking(db, booking_id)
    if user.role != UserRole.ADMIN and booking.user_id != user.id:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    booking = get_booking(db, booking_id)
    cancel_booking(db, booking, user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
