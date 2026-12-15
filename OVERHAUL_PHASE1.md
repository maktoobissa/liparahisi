# LipaRahisi Overhaul — Phase 1

This is a working-copy change set. It does not include the original `.env`, old `.env` backups, local databases, database backups, nested ZIP archives, `.git`, virtual environments, or unrelated `Makvee-GPS` files.

## Changes in this phase

- Payment completion now accepts only `PENDING` orders (while already `COMPLETED` orders remain idempotent). `FAILED`, `EXPIRED`, and `CANCELLED` orders are not automatically promoted to `COMPLETED`.
- The Abliner completion entry point rejects terminal order states before attempting completion.
- PesaPal Sandbox completion checks the conditional order update's row count before writing a delivery event.
- Single-item stock deduction uses one conditional update (`stock_quantity >= 1`) and aborts the transaction if stock cannot be claimed.
- PostgreSQL pool sizes/timeouts and Redis connection limits are configurable per process.
- Rate limiting uses Redis atomic counters when Redis is configured, so counters can be shared between API instances; it falls back to the existing database counter when Redis is unavailable.
- Docker Compose no longer silently falls back to predictable database passwords or internal service tokens. Set unique values in `.env` before starting the stack.
- Added regression tests for terminal payment states and Redis rate-limit behavior.

## Validation

- Python syntax: 38 files checked, no syntax errors.
- Backend unittest suite: 80 tests passed.
- Frontend API tests: 5 tests passed.
- Frontend production build was not run because `node_modules` is intentionally excluded and package installation is unavailable in this execution environment.
- Docker Compose validation was not run because the Docker CLI is unavailable here.
- PostgreSQL and real Redis infrastructure were not available. The backend tests used isolated SQLite databases; temporary import stubs prevented any external database/cache connection. Redis behavior was tested with mocks.
- Provider tests are mocked. No live payment request or charge was made. Keep all live-payment flags disabled.

## Required security follow-up

The original uploaded archive contained old `.env` backup files. Treat credentials from those files as exposed and rotate the relevant database, AWS/S3, admin, provider, email, and service-token credentials before production. This phase package intentionally excludes those files and contains no live secrets.

## Remaining work

This is Phase 1, not a production-readiness certification. Next phases should add durable payment-attempt/webhook-event records and reconciliation, review session and CSRF behavior, audit database migrations and query/index plans, review upload and tenant isolation paths, validate service boundaries and deployment topology, then run PostgreSQL/Redis and frontend production-build tests in the user's environment.
