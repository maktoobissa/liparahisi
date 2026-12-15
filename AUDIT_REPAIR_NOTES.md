# LipaRahisi audit repair notes

## Changes in this review copy
- Added an atomic Abliner webhook event claim with `PROCESSING`, `PROCESSED`, and `FAILED` states.
- Existing webhook rows migrate as `PROCESSED`, preventing old callbacks from being replayed as new.
- A duplicate completed event returns as duplicate; a concurrent active claim responds with HTTP 503 and `Retry-After`; failed or stale claims can be retried.
- Payment completion remains independently idempotent; if the process stops after payment mutation but before event completion, a retry can safely re-enter the existing idempotent completion path.
- Removed UTF-8 BOM from `backend/backup_worker.py`.
- Corrected README backup-worker/encryption description.
- Added `.gitignore` and `.dockerignore` exclusions for archives, local DB files, and backup artifacts.

## Validation limitations
- Python syntax compilation can be run without project services.
- Full Python tests require project dependencies (including `psycopg[binary,pool]`) and a compatible test runtime.
- Docker build, PostgreSQL concurrency tests, and a real backup restore drill must be run on the developer machine before deployment.
- No live payment, cloud backup, database migration, git commit, or deployment was performed by this review.
