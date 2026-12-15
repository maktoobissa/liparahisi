# LipaRahisi architecture migration — Phase 0

## What changed in this package
- Added `backend.app:app` as the canonical ASGI import path.
- Updated the Docker runtime default and README command to use `backend.app:app`.
- Added explicit package boundaries for `core`, `infrastructure`, `api`, and business modules.
- Preserved `backend.main` as the compatibility implementation so existing service imports and routes are not silently broken.

## What has NOT changed
- Business logic has not yet been moved out of `backend/main.py`.
- Existing `services/*` applications still import functions and schemas from `backend.main`.
- No database schema, live credentials, `.env`, database backups, or real payment settings are included.
- No live payment calls or production database operations were performed.

## Why this is staged
The current service apps import many symbols directly from `backend.main`. Moving the monolith in one operation would risk circular imports, path changes, and route regressions. The safe migration is capability-by-capability: first characterize behavior, then move one module and its tests, switch callers, and finally remove compatibility code.

## Next extraction order
1. Core configuration, security primitives, and database lifecycle.
2. Identity and session services.
3. Catalog and inventory.
4. Checkout and payment orchestration/provider adapters.
5. Orders, delivery, payouts, notifications, and admin.
6. Remove the legacy implementation only after import-graph and full-suite checks pass.

## Validation performed
- Python source compilation is checked as part of this phase.
- Full integration tests must be rerun in the user's project environment with its supported Python/dependency versions and PostgreSQL/Redis services before adoption.
