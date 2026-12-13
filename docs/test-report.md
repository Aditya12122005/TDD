# Quality and test report

Run date: 2026-12-13 (local project date).

## Results

| Check | Result |
|---|---|
| Backend Pytest suite | 35 passed, 0 failed |
| Backend line coverage | 90% (620 statements, 64 missed) |
| Frontend ESLint | Passed |
| Frontend production build | Passed; 2,287 modules transformed |
| Alembic upgrade and downgrade | Passed on SQLite |
| Alembic metadata drift check | Passed (`No new upgrade operations detected`) |
| Existing-user migration check | Existing user row remained after upgrade and downgrade |

Pytest emitted one Starlette warning: use of `httpx` with `starlette.testclient` is deprecated and recommends `httpx2`. It did not affect the test result.

## Test environment and coverage

The full backend suite was run with isolated SQLite application and test databases because the configured local PostgreSQL service did not respond. Coverage was collected with `pytest --cov=app --cov-report=term`. The concurrent booking test uses eight requests competing for three seats and confirms that exactly three reservations succeed.

PostgreSQL-specific deployment behavior, including enum DDL and row locking under the target PostgreSQL 18 server, was not exercised in this environment. The implementation uses a conditional SQL `UPDATE` for seat allocation, which is the database-atomic guard used by the concurrency test.

The UI was built and linted. A browser screenshot could not be captured: the in-app browser failed to attach twice while opening the local Vite preview. No screenshot has been fabricated.

## Coverage gaps

Coverage is 90%. The interactive admin CLI entry point has no direct automated coverage, and several not-found / conflict branches are not covered. Booking provisioning and key authorization rules have endpoint coverage; the separate PostgreSQL deployment path still needs verification against a live PostgreSQL server.
