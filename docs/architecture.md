# Architecture

## Overview

Eventide is a React single page application backed by a FastAPI REST API. PostgreSQL is the intended persistent database. SQLAlchemy models describe the schema; Alembic applies schema changes. Pydantic schemas validate requests and filter responses. Route handlers enforce authentication and call service functions for booking and event rules.

```text
React pages and components
        │ Axios + bearer JWT
        ▼
FastAPI routers ── auth dependencies ── Pydantic schemas
        │
        ▼
SQLAlchemy services and models
        │
        ▼
PostgreSQL
```

## Authentication and authorization

Registration creates customer accounts only. Passwords are hashed with Argon2. Login issues a signed JWT; `GET /api/auth/me` validates it against an active database user. Administrator access uses the `get_current_admin` dependency. The first administrator is provisioned on a trusted host with `python -m app.create_admin`; the password is entered using a hidden prompt and no public admin registration route exists.

The frontend stores the access token in browser local storage and attaches it through the shared Axios client. Protected routes improve navigation, while the API remains the authorization boundary.

## Booking consistency

Booking creation performs one conditional SQL update that decrements `available_seats` only when enough seats remain and the booking window is open. The booking insert and seat update share one SQLAlchemy transaction. Concurrent updates serialize at the database row; a losing request gets a conflict response. Cancellation conditionally changes a confirmed booking to cancelled, restores seats in the same transaction, and rejects a second cancellation.

## Configuration

Backend settings load from environment variables and `backend/.env`. `CORS_ORIGINS` is a comma-separated allowlist. The frontend API origin comes from `VITE_API_BASE_URL`. Secret values belong in local environment files and are excluded from Git.

## Repository areas

- `backend/app/api`: HTTP routes and authorization dependencies
- `backend/app/services`: business logic and transaction boundaries
- `backend/app/models`: SQLAlchemy persistence models
- `backend/app/schemas`: request and response validation
- `backend/migrations`: Alembic environment and revision history
- `frontend/src`: route pages, shared components, auth state, and API client
- `backend/tests`: endpoint and business rule tests
