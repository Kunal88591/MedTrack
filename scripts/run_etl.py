"""
scripts/run_etl.py — Entry point to run the full ETL pipeline.

Usage:
    python scripts/run_etl.py
    python scripts/run_etl.py --csv /path/to/custom.csv
    docker compose exec app python scripts/run_etl.py

The script:
  1. Initialises the DB connection pool
  2. Calls ingest() which orchestrates validate → normalize → bulk-insert
  3. Exits with code 0 on success, 1 on failure
"""

from __future__ import annotations

import argparse
import logging
import os
import sys

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import init_pool, close_pool
from app.etl.ingest import ingest

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("run_etl")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="MedTrack ETL Pipeline — ingest raw clinical CSV into PostgreSQL."
    )
    parser.add_argument(
        "--csv",
        type=str,
        default=None,
        help="Path to the raw input CSV file (default: data/sample_raw_data.csv)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    logger.info("Initialising database connection pool …")
    try:
        init_pool()
    except Exception as exc:
        logger.critical("Failed to connect to database: %s", exc)
        sys.exit(1)

    try:
        count = ingest(csv_path=args.csv)
        logger.info("ETL pipeline complete. Total ingested: %d", count)
    except Exception as exc:
        logger.error("ETL pipeline failed: %s", exc)
        sys.exit(1)
    finally:
        close_pool()
        logger.info("Connection pool closed.")


if __name__ == "__main__":
    main()
