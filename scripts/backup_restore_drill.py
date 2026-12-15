"""Restore an explicitly selected S3 PostgreSQL backup into a local disposable test DB.

Safety requirements:
- RESTORE_DRILL_DATABASE_URL must point to a dedicated LOCAL test PostgreSQL cluster.
- ALLOW_RESTORE_DRILL=YES must be set explicitly.
- The production DATABASE_URL is never used as a fallback.
"""
import os
import secrets
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import boto3
import psycopg
from botocore.config import Config
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def database_url_with_name(url: str, name: str) -> str:
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, f"/{name}", parts.query, parts.fragment))


def main() -> None:
    if os.getenv("ALLOW_RESTORE_DRILL", "").strip() != "YES":
        raise SystemExit("Safety stop: set ALLOW_RESTORE_DRILL=YES only after confirming this is a disposable local test cluster.")

    source_url = os.getenv("RESTORE_DRILL_DATABASE_URL", "").strip()
    bucket = os.getenv("BACKUP_S3_BUCKET", "").strip()
    key = os.getenv("BACKUP_RESTORE_OBJECT_KEY", "").strip()
    if not source_url.startswith(("postgres://", "postgresql://")):
        raise SystemExit("Set RESTORE_DRILL_DATABASE_URL to a dedicated local PostgreSQL test cluster.")
    normalized = source_url.replace("postgres://", "postgresql://", 1)
    parsed = urlsplit(normalized)
    if parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise SystemExit("Safety stop: restore drill only accepts a loopback PostgreSQL host.")
    if not bucket or not key or not key.endswith(".dump"):
        raise SystemExit("Set BACKUP_S3_BUCKET and an exact BACKUP_RESTORE_OBJECT_KEY ending in .dump.")

    admin_url = database_url_with_name(normalized, "postgres")
    test_db = f"lr_restore_test_{secrets.token_hex(6)}"
    test_url = database_url_with_name(normalized, test_db)
    endpoint = os.getenv("BACKUP_S3_ENDPOINT_URL", "").strip() or None
    region = os.getenv("AWS_DEFAULT_REGION", "").strip() or None
    client = boto3.client(
        "s3", endpoint_url=endpoint, region_name=region,
        config=Config(retries={"mode": "standard", "max_attempts": 5},
                      connect_timeout=10, read_timeout=120),
    )

    created = False
    try:
        with tempfile.TemporaryDirectory(prefix="liparahisi-restore-drill-") as directory:
            archive = Path(directory) / "backup.dump"
            client.download_file(bucket, key, str(archive))
            if not archive.is_file() or archive.stat().st_size <= 0:
                raise RuntimeError("Downloaded backup is empty.")
            restore_bin = os.getenv("PG_RESTORE_PATH", "pg_restore")
            subprocess.run([restore_bin, "--list", str(archive)], check=True,
                           capture_output=True, text=True, timeout=120)
            with psycopg.connect(admin_url, autocommit=True, connect_timeout=10) as admin:
                admin.execute(f'CREATE DATABASE "{test_db}"')
                created = True
            subprocess.run([
                restore_bin, "--exit-on-error", "--no-owner", "--no-acl",
                "--dbname", test_url, str(archive),
            ], check=True, capture_output=True, text=True, timeout=30 * 60)
            with psycopg.connect(test_url, connect_timeout=10) as restored:
                rows = restored.execute("""SELECT table_name FROM information_schema.tables
                    WHERE table_schema='public' AND table_type='BASE TABLE'""").fetchall()
                names = {row[0] for row in rows}
                required = {"users", "products", "orders", "sessions"}
                missing = sorted(required - names)
                if missing:
                    raise RuntimeError(f"Restore is missing critical tables: {', '.join(missing)}")
                counts = {
                    table: restored.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                    for table in sorted(required)
                }
            print({
                "status": "RESTORE_OK", "temporary_database": test_db,
                "object_key": key, "archive_bytes": archive.stat().st_size,
                "table_count": len(names), "critical_row_counts": counts,
            })
    finally:
        if created:
            with psycopg.connect(admin_url, autocommit=True, connect_timeout=10) as admin:
                admin.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = %s AND pid <> pg_backend_pid()", (test_db,)
                )
                admin.execute(f'DROP DATABASE IF EXISTS "{test_db}"')


if __name__ == "__main__":
    main()
