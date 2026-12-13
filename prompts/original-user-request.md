# Event Ticket Booking System — Complete Development Instructions

Act as a senior full-stack engineer, software architect, database engineer, and QA engineer.

Your task is to complete my existing Event Ticket Booking System from its current state to a fully functional, tested, assessment-ready application.

## 1. Existing technology stack

Backend:
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL 18
- JWT authentication
- Argon2 password hashing
- Pydantic

Frontend:
- React
- Vite
- Tailwind CSS
- Axios
- React Router DOM
- Lucide React

Testing:
- Pytest
- Pytest-cov

## 2. Existing project status

Phase 0 is complete:
- .gitignore configured.
- backend/.env.example created.
- pytest.ini configured.
- README initialized.
- .env removed from Git index and ignored.
- 9 tests passing.

Authentication is implemented:
- User registration.
- Duplicate email protection.
- Argon2 password hashing.
- JWT login.
- JWT token generation.
- GET /api/auth/me.
- Customer and admin roles.

Authentication must be preserved. Do not rewrite working code unnecessarily.

## 3. Development rules

1. Inspect the complete existing project before making changes.
2. Never recreate the project from scratch.
3. Follow strict TDD: RED → GREEN → REFACTOR.
4. Write tests before implementing each feature.
5. Use clean architecture and reusable components.
6. Use PostgreSQL for persistent storage.
7. Use database transactions for booking operations.
8. Prevent overbooking and concurrent booking inconsistencies.
9. Enforce authorization on the backend.
10. Never expose passwords, tokens, or secrets in logs or responses.
11. Never commit .env or credentials.
12. Do not use mock data in production functionality.
13. Do not silently skip failing tests.
14. Run tests after every development phase.
15. Commit completed milestones separately with meaningful Git messages.
16. Include the AI co-author trailer on AI-assisted commits:
Co-authored-by: ChatGPT <AI@users.noreply.github.com>

## 4. Phase 1 — Authentication hardening

Complete:
- ProfileResponse schema.
- Expired JWT tests.
- Malformed JWT subject tests.
- Inactive user rejection.
- Invalid token rejection.
- Customer/admin authorization tests.
- Environment-based CORS configuration.
- Safe admin creation mechanism.
- Remove unused duplicate code after verification.

Preserve existing registration, login, and profile API contracts.

## 5. Phase 2 — Event management

Create the Event model with:
- id
- title
- description
- venue
- city
- start_datetime
- end_datetime
- booking_start_datetime
- booking_end_datetime
- ticket_price
- total_seats
- available_seats
- status
- created_by
- created_at
- updated_at

Implement:

POST /api/events/
GET /api/events/
GET /api/events/{event_id}
GET /api/events/search
PUT /api/events/{event_id}
DELETE /api/events/{event_id}
POST /api/events/{event_id}/seats

Rules:
- Only admins can create, edit, delete, or add seats.
- Public users can browse upcoming events.
- Validate event dates and ticket prices.
- Never allow available seats to exceed total seats.
- Prevent deleting events with active bookings.
- Add pagination and useful search filters.

Write tests before implementing each endpoint.

## 6. Phase 3 — Booking system

Create Booking model with:
- id
- user_id
- event_id
- quantity
- total_price
- booking_reference
- status
- created_at
- cancelled_at

Implement:

POST /api/bookings/
GET /api/bookings/my-bookings
GET /api/bookings/{booking_id}
DELETE /api/bookings/{booking_id}

Rules:
- Authentication required.
- Customers can book tickets.
- Customers can access only their own bookings.
- Admins can inspect all bookings.
- Validate booking windows.
- Validate seat availability.
- Calculate prices on the backend.
- Generate unique booking references.
- Prevent duplicate cancellation.
- Restore seats when cancellation is allowed.
- Use transactions and PostgreSQL row-level locking or an equivalent safe atomic strategy.
- Prevent concurrent requests from overselling tickets.

Write comprehensive tests for all business rules.

## 7. Phase 4 — Database migrations

Implement Alembic.

Requirements:
- Configure Alembic with the existing SQLAlchemy Base.
- Create initial migrations for users, events, and bookings.
- Support upgrade and downgrade.
- Do not delete existing database data.
- Document migration commands.
- Keep isolated test database setup working.

## 8. Phase 5 — React frontend

Complete the existing React/Vite frontend.

Create a professional, modern, responsive ticket booking interface.

Pages:
- Home
- Register
- Login
- Event listing
- Event details
- Customer dashboard
- My bookings
- Booking details
- Admin dashboard
- Event creation
- Event editing
- Booking management
- Not found page

Requirements:
- Centralized Axios client.
- API integration using environment variables.
- Authentication state management.
- Protected routes.
- Role-based navigation.
- Form validation.
- Loading states.
- Error notifications.
- Responsive design.
- Reusable components.
- Real backend data.

Customer experience:
- Browse events.
- Search and filter.
- View event details.
- Select ticket quantity.
- Book tickets.
- View bookings.
- Cancel eligible bookings.

Admin experience:
- Create events.
- Edit events.
- Delete events.
- Add seats.
- View bookings.
- View dashboard statistics.

## 9. Phase 6 — Admin analytics

Implement real database-backed analytics:
- Total users.
- Total events.
- Total bookings.
- Tickets sold.
- Available seats.
- Revenue.
- Event popularity.
- Booking trends.

Protect every admin endpoint with server-side authorization.

## 10. Phase 7 — Complete quality audit

Verify:
- All backend tests.
- Frontend build.
- API integrations.
- JWT security.
- Role authorization.
- Database persistence.
- Booking ownership.
- Cancellation.
- Concurrent booking.
- Input validation.
- Error handling.
- CORS.
- Environment configuration.

Run Pytest with coverage and report actual results.

Fix critical failures before proceeding.

## 11. Phase 8 — Documentation and submission

Complete:
- README.md.
- Architecture documentation.
- Database schema documentation.
- API documentation.
- Installation guide.
- Environment setup.
- Backend startup.
- Frontend startup.
- Test execution.
- Test report.
- Screenshots.
- Mandatory My AI Usage section.
- Complete AI conversation history in prompts/.

Do not fabricate AI conversations, screenshots, or test results.

## 12. Phase 9 — Final evaluation

Evaluate the finished application against the original technical assessment.

Produce:
- Requirement checklist.
- Implemented feature list.
- Test report.
- Coverage report.
- Security findings.
- Known limitations.
- Git history review.
- Submission readiness report.

## 13. Execution strategy

Do not attempt to implement everything in one uncontrolled change.

Work phase by phase.

For every phase:
1. Inspect relevant files.
2. Explain the implementation plan.
3. Write failing tests.
4. Implement the minimum required functionality.
5. Run tests.
6. Refactor.
7. Run the full test suite.
8. Review changes.
9. Commit the milestone.
10. Update documentation.

Start with Phase 1.

Continue through subsequent phases only after the previous phase passes its verification criteria.

If you encounter a blocker, explain it, resolve it, and verify the fix before continuing.

At the end of each phase, provide a concise completion report with files changed, tests passed, tests failed, and remaining issues.