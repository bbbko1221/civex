"""Sauvegarde PostgreSQL (pg_dump) de la base CIVEX.

Usage : python tools/backup_db.py
Écrit un fichier daté dans data/backups/ (format custom, restaurable avec
pg_restore).
"""
from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from sqlalchemy.engine.url import make_url

ROOT = Path(__file__).resolve().parents[1]
BACKUP_DIR = ROOT / "data" / "backups"


def find_pg_dump() -> str | None:
    configured = os.getenv("PG_DUMP", "").strip()
    if configured and Path(configured).is_file():
        return configured
    found = shutil.which("pg_dump")
    if found:
        return found
    base = Path(r"C:\Program Files\PostgreSQL")
    if base.is_dir():
        for folder in sorted(base.iterdir(), reverse=True):
            candidate = folder / "bin" / "pg_dump.exe"
            if candidate.is_file():
                return str(candidate)
    return None


def main() -> None:
    url = make_url(
        os.getenv("CIVEX_DATABASE_URL", "postgresql+psycopg2://postgres@127.0.0.1:5432/civex")
    )
    if not url.drivername.startswith("postgresql"):
        raise SystemExit("La sauvegarde pg_dump ne concerne que PostgreSQL.")

    executable = find_pg_dump()
    if not executable:
        raise SystemExit("pg_dump introuvable : installer le client PostgreSQL ou définir PG_DUMP.")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = BACKUP_DIR / f"civex_{stamp}.dump"

    command = [
        executable,
        "-h", url.host or "127.0.0.1",
        "-p", str(url.port or 5432),
        "-U", url.username or "postgres",
        "-Fc",
        "-f", str(output),
        url.database or "civex",
    ]
    environment = dict(os.environ)
    if url.password:
        environment["PGPASSWORD"] = url.password

    subprocess.run(command, check=True, env=environment)
    print(f"Sauvegarde créée : {output}")


if __name__ == "__main__":
    main()
