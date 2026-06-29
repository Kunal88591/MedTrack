"""
scripts/run_migrations.py — Idempotent SQL migration runner.

Runs all .sql files in /migrations/ in lexicographic order.
Each migration is executed in its own transaction; failures are reported
without aborting subsequent migrations.

Usage:
    python scripts/run_migrations.py
    docker compose exec app python scripts/run_migrations.py
"""

from __future__ import annotations

import logging
import os
import sys

import psycopg2

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("migrations")

DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     int(os.getenv("DB_PORT", "5432")),
    "dbname":   os.getenv("DB_NAME",     "medtrack_db"),
    "user":     os.getenv("DB_USER",     "medtrack_user"),
    "password": os.getenv("DB_PASSWORD", "medtrack_pass"),
}

MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), "..", "migrations")


def get_migration_files() -> list[str]:
    """Return sorted list of .sql files in the migrations directory."""
    mdir = os.path.abspath(MIGRATIONS_DIR)
    if not os.path.isdir(mdir):
        logger.error("Migrations directory not found: %s", mdir)
        sys.exit(1)

    files = sorted(
        f for f in os.listdir(mdir) if f.endswith(".sql")
    )
    return [os.path.join(mdir, f) for f in files]


def run_migrations() -> None:
    files = get_migration_files()
    if not files:
        logger.warning("No .sql migration files found in %s", MIGRATIONS_DIR)
        return

    print("\n" + "═" * 60)
    print("  MedTrack — Database Migration Runner")
    print("═" * 60)

    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False
    except psycopg2.OperationalError as exc:
        logger.critical("Cannot connect to database: %s", exc)
        sys.exit(1)

    success_count = 0
    fail_count    = 0

    for filepath in files:
        filename = os.path.basename(filepath)
        print(f"\n  Running: {filename}")

        with open(filepath, "r", encoding="utf-8") as fh:
            sql = fh.read()

        try:
            with conn.cursor() as cur:
                cur.execute(sql)
            conn.commit()
            logger.info("  ✓ %s — applied successfully.", filename)
            success_count += 1
        except psycopg2.Error as exc:
            conn.rollback()
            logger.error("  ✗ %s — FAILED: %s", filename, exc.pgerror or str(exc))
            fail_count += 1

    conn.close()

    print("\n" + "─" * 60)
    print(f"  Migrations complete: {success_count} succeeded, {fail_count} failed.")
    print("─" * 60 + "\n")

    if fail_count:
        sys.exit(1)


if __name__ == "__main__":
    run_migrations()
