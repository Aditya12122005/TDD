from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.auth import router as auth_router
from app.core.config import settings
from app.api.events import router as events_router
from app.api.bookings import router as bookings_router
from app.api.analytics import router as analytics_router


app = FastAPI(
    title="Event Ticket Booking System",
    description="REST API for managing events and ticket bookings",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)
app.include_router(analytics_router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Event Ticket Booking System"
    }
