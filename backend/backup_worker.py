import asyncio
import logging
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

from backend.backup import run_backup_scheduler


logger = logging.getLogger("liparahisi.backup_worker")
POSTGRES_ADVISORY_LOCK_ID = 73120420261124


async def run_worker():
    database_url = os.getenv("DATABASE_URL", "").strip()
    lock_connection = None

    try:
        if database_url:
            if database_url.startswith("postgres://"):
                database_url = "postgresql://" + database_url[len("postgres://"):]

            lock_connection = psycopg.connect(
                database_url,
                autocommit=True,
                connect_timeout=10,
            )

            acquired = lock_connection.execute(
                "SELECT pg_try_advisory_lock(%s)",
                (POSTGRES_ADVISORY_LOCK_ID,),
            ).fetchone()[0]

            if not acquired:
                logger.error("Another LipaRahisi backup worker already holds the lock.")
                return
        else:
            logger.warning(
                "DATABASE_URL is not set. Local SQLite mode has no cross-machine worker lock."
            )

        logger.info("LipaRahisi independent backup worker started.")
        await run_backup_scheduler()

    finally:
        if lock_connection is not None:
            try:
                lock_connection.execute(
                    "SELECT pg_advisory_unlock(%s)",
                    (POSTGRES_ADVISORY_LOCK_ID,),
                )
            finally:
                lock_connection.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    asyncio.run(run_worker())
