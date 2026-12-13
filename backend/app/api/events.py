from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.security import get_current_admin
from app.database import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventPage, EventResponse, EventUpdate, SeatAddition
from app.services.event_service import (
    add_event_seats, create_event, delete_event, get_public_event,
    list_all_events, list_events, update_event,
)

router = APIRouter(prefix="/api/events", tags=["Events"])


def _browse(db: Session, q, city, date_from, date_to, min_price, max_price, page, page_size):
    items, total = list_events(
        db, q=q, city=city, date_from=date_from, date_to=date_to,
        min_price=min_price, max_price=max_price, page=page, page_size=page_size,
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/search", response_model=EventPage)
def search_events(
    q: str | None = None,
    city: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return _browse(db, q, city, date_from, date_to, min_price, max_price, page, page_size)


@router.get("/manage", response_model=EventPage)
def manage_events(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    items, total = list_all_events(db, page=page, page_size=page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/manage/{event_id}", response_model=EventResponse)
def manage_event_detail(event_id: int, db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.get("/", response_model=EventPage)
def browse_events(
    city: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return _browse(db, None, city, date_from, date_to, min_price, max_price, page, page_size)


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event_route(data: EventCreate, db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    return create_event(db, data, admin.id)


@router.get("/{event_id}", response_model=EventResponse)
def event_detail(event_id: int, db: Session = Depends(get_db)):
    return get_public_event(db, event_id)


@router.put("/{event_id}", response_model=EventResponse)
def edit_event(event_id: int, changes: EventUpdate, db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return update_event(db, event, changes)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_event(event_id: int, db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    delete_event(db, event)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/seats", response_model=EventResponse)
def increase_event_seats(event_id: int, addition: SeatAddition, db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return add_event_seats(db, event, addition.seats)
