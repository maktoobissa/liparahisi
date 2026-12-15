"""Read-only LipaRahisi production-readiness inventory; never prints secret values."""
import argparse
import os
import shutil
import subprocess
from pathlib import Path
from dotenv import load_dotenv


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=str(Path(__file__).resolve().parents[1]))
    root = Path(parser.parse_args().project_root).resolve()
    load_dotenv(root / ".env")
    checks = {
        "Dockerfile": (root / "Dockerfile").is_file(),
        "Compose": (root / "compose.yaml").is_file(),
        "Render blueprint": (root / "render.yaml").is_file(),
        "GitHub CI workflow": (root / ".github" / "workflows" / "ci.yml").is_file(),
        "Backup worker": (root / "backend" / "backup_worker.py").is_file(),
        "Restore drill": (root / "scripts" / "backup_restore_drill.py").is_file(),
        "Load test": (root / "scripts" / "load_test.py").is_file(),
        "Docker CLI": shutil.which("docker") is not None,
        "pg_dump": shutil.which(os.getenv("PG_DUMP_PATH", "pg_dump")) is not None,
        "pg_restore": shutil.which(os.getenv("PG_RESTORE_PATH", "pg_restore")) is not None,
    }
    env_keys = [
        "DATABASE_URL", "BACKUP_S3_BUCKET", "BACKUP_S3_ENDPOINT_URL",
        "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION",
        "BACKUP_RESTORE_OBJECT_KEY", "RESTORE_DRILL_DATABASE_URL",
    ]
    print("LIPARAHISI READINESS CHECK")
    for label, ok in checks.items():
        print(f"[{'OK' if ok else 'MISSING'}] {label}")
    print("\nEnvironment variable presence only (values are never displayed):")
    for key in env_keys:
        print(f"[{'SET' if os.getenv(key) else 'NOT SET'}] {key}")
    print("\nRender worker cost: render.yaml declares a Starter background worker; do not activate without reviewing current pricing.")
    print("No deployment, remote database action, Git operation or payment action was performed.")
    missing = [name for name, ok in checks.items() if name not in ("Docker CLI", "pg_dump", "pg_restore") and not ok]
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
