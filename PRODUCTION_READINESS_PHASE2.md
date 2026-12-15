# LipaRahisi Production Readiness Phase 2

## Included
- Five-minute server-enforced idle session expiry. Only an explicit foreground activity heartbeat refreshes the timer, so background polling cannot keep an idle session alive. The 30-day absolute expiry remains as a separate upper bound.
- Versioned SQL migration runner with PostgreSQL transaction-scoped advisory lock; legacy bootstrap remains for existing installations.
- PostgreSQL pool startup wait, health checks, bounded connection lifetime and reconnect configuration.
- Isolated S3 PostgreSQL restore drill (`scripts/backup_restore_drill.py`). It downloads one explicitly selected `.dump`, restores only into a generated disposable database, verifies critical tables, then drops only that generated database.
- Render background worker declaration. It requires S3 environment variables to be set in Render. The worker uses a Starter plan in this blueprint; confirm pricing before applying.
- CI jobs for backend, frontend, PostgreSQL migration repeatability and Docker image build.
- QR/barcode libraries are loaded on demand rather than in the initial frontend bundle.

## Operator validation still required
1. Run the full backend suite and frontend tests/build on the current local checkout.
2. Build the Docker image locally or rely on the GitHub Actions Docker job; no deployment is performed by this patch.
3. Configure the Render worker's S3 bucket, access key, secret, region and endpoint. Do not turn on live payment flags as part of this work.
4. Run the restore drill with `BACKUP_RESTORE_OBJECT_KEY` set to an exact known backup key. It requires `pg_restore` and `DATABASE_URL` access to create/drop a uniquely named temporary database in the same PostgreSQL cluster.
5. Confirm the Render database plan, persistence, backups, worker pricing and service sizing before production. The current free web/database entries remain preview configuration.
6. Add secrets in GitHub/Render secret stores; never commit `.env`, `.env.backup*`, or provider credentials.

## Migration compatibility
The existing `initialize_db()` schema bootstrap and additive compatibility checks remain in place to avoid breaking current databases. New schema changes should be added as ordered SQL files in `backend/migrations/NNNN_description.sql`; do not edit already-applied migration files.
