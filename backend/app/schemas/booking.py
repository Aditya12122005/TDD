from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.booking import BookingStatus


class BookingCreate(BaseModel):
    event_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    event_id: int
    quantity: int
    total_price: Decimal
    booking_reference: str
    status: BookingStatus
    created_at: datetime
    cancelled_at: datetime | None
