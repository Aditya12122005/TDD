# API reference

The API is served from the FastAPI backend. Interactive OpenAPI docs are available at `/docs` when it is running. Authenticated routes use `Authorization: Bearer <access_token>`.

## Authentication

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register a customer |
| POST | `/api/auth/login` | Public | Issue an access token |
| GET | `/api/auth/me` | Authenticated | Get the safe user profile |

## Events

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/api/events/` | Admin | Create an event |
| GET | `/api/events/` | Public | Browse upcoming scheduled events |
| GET | `/api/events/search` | Public | Search by title, description, venue, city, dates, or price |
| GET | `/api/events/{event_id}` | Public | View an upcoming event |
| GET | `/api/events/manage` | Admin | List all events, including cancelled and completed events |
| GET | `/api/events/manage/{event_id}` | Admin | View an event for management |
| PUT | `/api/events/{event_id}` | Admin | Update event details |
| DELETE | `/api/events/{event_id}` | Admin | Delete an event with no active bookings |
| POST | `/api/events/{event_id}/seats` | Admin | Add seats |

Browse endpoints return `{ items, total, page, page_size }`; `page_size` is limited to 100.

## Bookings

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/api/bookings/` | Customer | Reserve tickets; backend calculates price |
| GET | `/api/bookings/my-bookings` | Authenticated | List the current user's bookings |
| GET | `/api/bookings/` | Admin | Inspect all bookings |
| GET | `/api/bookings/{booking_id}` | Owner or admin | View a booking |
| DELETE | `/api/bookings/{booking_id}` | Owner | Cancel before the event starts |

## Analytics

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/api/analytics/overview` | Admin | Counts, sales, revenue, event popularity, and 30-day booking trends |

Error responses use FastAPI's standard `detail` field. Invalid input returns 422, unauthenticated requests return 401, authorization failures return 403, missing or non-owned bookings return 404, and booking conflicts return 409.
