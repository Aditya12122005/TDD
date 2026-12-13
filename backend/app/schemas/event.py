from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.event import EventStatus


class EventFields(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=10000)
    venue: str = Field(min_length=2, max_length=200)
    city: str = Field(min_length=2, max_length=120)
    start_datetime: datetime
    end_datetime: datetime
    booking_start_datetime: datetime
    booking_end_datetime: datetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    total_seats: int = Field(gt=0, le=1000000)

    @field_validator("start_datetime", "end_datetime", "booking_start_datetime", "booking_end_datetime")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Datetime values must include a timezone")
        return value

    @model_validator(mode="after")
    def validate_schedule(self):
        if self.end_datetime <= self.start_datetime:
            raise ValueError("Event end must be after event start")
        if self.booking_end_datetime < self.booking_start_datetime:
            raise ValueError("Booking end must not precede booking start")
        if self.booking_end_datetime > self.start_datetime:
            raise ValueError("Booking must close by the event start")
        return self


class EventCreate(EventFields):
    pass


class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=10000)
    venue: str | None = Field(default=None, min_length=2, max_length=200)
    city: str | None = Field(default=None, min_length=2, max_length=120)
    start_datetime: datetime | None = None
    end_datetime: datetime | None = None
    booking_start_datetime: datetime | None = None
    booking_end_datetime: datetime | None = None
    ticket_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    total_seats: int | None = Field(default=None, gt=0, le=1000000)
    status: EventStatus | None = None

    @model_validator(mode="after")
    def reject_explicit_nulls(self):
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Updated event values cannot be null")
        return self


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    venue: str
    city: str
    start_datetime: datetime
    end_datetime: datetime
    booking_start_datetime: datetime
    booking_end_datetime: datetime
    ticket_price: Decimal
    total_seats: int
    available_seats: int
    status: EventStatus
    created_by: int
    created_at: datetime
    updated_at: datetime


class SeatAddition(BaseModel):
    seats: int = Field(gt=0, le=1000000)


class EventPage(BaseModel):
    items: list[EventResponse]
    total: int
    page: int
    page_size: int
