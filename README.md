# Event Ticket Booking System

REST API and web client for browsing events and booking tickets. Built as a technical assessment with a FastAPI backend and a React frontend.

## Technology stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI (Python) |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Auth | JWT (`python-jose`) |
| Password hashing | Argon2 via `pwdlib` |
| Frontend | React + Vite |
| Styling | Tailwind CSS |
| Testing | Pytest |

## Current features

- Health check endpoint
- PostgreSQL configuration via environment variables
- Alembic migrations for users, events, and bookings
- User registration with duplicate-email validation
- Argon2 password hashing
- JWT login and access-token issuance
- Authenticated profile endpoint (`GET /api/auth/me`)
- Environment-configured CORS origins
- First administrator provisioning through a local interactive CLI
- Searchable, paginated event discovery with admin event management
- Seat updates guarded by database constraints
- Customer bookings, unique references, ownership checks, cancellation, and atomic seat reservation
- Admin booking inspection and database-backed analytics
- Responsive React interface for customers and administrators
- Alembic schema migrations

## Project structure

```
event-ticket-booking/
├── backend/
│   ├── app/
│   │   ├── api/           # Route handlers
│   │   ├── core/          # Settings and security helpers
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── services/      # Business logic
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/              # React + Vite client
├── .gitignore
└── README.md
```

## PostgreSQL configuration

1. Create two databases (names can match your `.env`):
   - `event_ticket_booking` — application
   - `event_ticket_booking_test` — automated tests
2. Copy `backend/.env.example` to `backend/.env`.
3. Set `DATABASE_URL`, `TEST_DATABASE_URL`, and `SECRET_KEY` in `backend/.env`.
4. Set `CORS_ORIGINS` to a comma-separated list of trusted frontend origins.
5. Do not commit `.env`.

Example URL shape:

```text
postgresql://USER:PASSWORD@localhost:5432/DATABASE_NAME
```

## Backend setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS / Linux
```

Edit `.env` with your local PostgreSQL credentials and a strong `SECRET_KEY`. Run migrations before starting the API:

```bash
alembic upgrade head
```

## Backend execution

From `backend` with the virtualenv active:

```bash
uvicorn app.main:app --reload
```

- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

### Provision the first administrator

From `backend` after migrations, run `python -m app.create_admin`. The local interactive command prompts for the administrator's name, email, and password without exposing the password in command arguments or an HTTP endpoint. Public registration always creates customer accounts.

## Frontend setup

```bash
cd frontend
npm install
# Copy .env.example to .env.local if the API is not at http://localhost:8000
npm run dev
```

During development, the Vite server proxies `/api` requests to the backend at `http://127.0.0.1:8000`. Set `VITE_API_BASE_URL` only when the API has a different origin. Start the backend first, then run Vite.

## Test execution

From `backend` with the virtualenv active and `TEST_DATABASE_URL` configured:

```bash
pytest
# or
pytest -v
```

Tests use `TEST_DATABASE_URL` and tear down tables after each test. For local runs with SQLite, set both database URLs before running pytest. Test results and quality limits are recorded in [docs/test-report.md](docs/test-report.md).

## Database migrations

From `backend` with the virtualenv active and `DATABASE_URL` set:

```bash
alembic upgrade head
alembic downgrade -1
alembic current
```

The initial upgrade creates users when needed and adds the events and bookings schema without dropping existing tables or rows. Downgrade removes event and booking tables only when they contain no rows and keeps the users table to preserve authentication data. Architecture and endpoint details are in [docs/architecture.md](docs/architecture.md), [docs/database-schema.md](docs/database-schema.md), and [docs/api.md](docs/api.md).

## My AI Usage

AI assistance was used to implement and review application code, tests, and documentation. The original user-provided development request is preserved in `prompts/original-user-request.md`. A complete chat export was not available, so no conversation history has been invented; see `prompts/README.md` for the archive status. Test results and known verification limits are in [docs/test-report.md](docs/test-report.md) and [docs/final-evaluation.md](docs/final-evaluation.md).
# TDD
