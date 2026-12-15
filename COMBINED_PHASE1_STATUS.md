# LipaRahisi Combined Phase 1

This package combines the Phase 0 modular package boundaries and canonical `backend.app:app`
entrypoint with the Phase 1 payment-state, Redis rate-limit, connection-pool configuration,
test, and Docker Compose hardening changes.

Important limitations:
- `backend/main.py` remains the legacy implementation; domain logic has NOT yet been fully extracted.
- `backend/app.py` is a compatibility adapter importing the existing `backend.main:app`.
- This package has not been deployed and has not performed live payment calls.
- Re-run the complete test suite in the project's supported environment, including PostgreSQL and Redis integration tests, before adoption.
- Keep the existing project and database backups. Do not overwrite production files until the migration gates are satisfied.
