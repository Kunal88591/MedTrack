"""
etl/ingest.py — Ingestion layer: reads CSV, validates, normalizes, bulk-inserts.

Flow:
  CSV → validate.py → normalize.py → PostgreSQL (executemany, parameterized)

Usage (standalone):
  python -m app.etl.ingest
  python scripts/run_etl.py
"""

from __future__ import annotations

import logging
import os
import sys

import pandas as pd

# Allow running as a standalone script
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.database import init_pool, get_db_cursor
from app.etl.validate import validate
from app.etl.normalize import normalize

logger = logging.getLogger("etl.ingest")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

CSV_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "data", "sample_raw_data.csv"
)

INSERT_SQL = """
    INSERT INTO vitals
        (patient_id, recorded_at, heart_rate, blood_pressure_systolic,
         blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT DO NOTHING
"""


def ingest(csv_path: str | None = None) -> int:
    """
    Full ETL pipeline: read → validate → normalize → insert.

    Returns the number of records successfully ingested.
    """
    path = csv_path or CSV_PATH
    abs_path = os.path.abspath(path)

    print(f"\n{'═' * 60}")
    print("  MedTrack ETL Pipeline")
    print(f"{'═' * 60}")
    print(f"  Source : {abs_path}\n")

    # ── Step 1: Read ──────────────────────────────────────────
    try:
        raw_df = pd.read_csv(abs_path, dtype=str, keep_default_na=True)
    except FileNotFoundError:
        logger.error("CSV file not found: %s", abs_path)
        raise

    raw_df = raw_df.replace({"": None})  # treat empty strings as NaN
    print(f"  [1/3] Read {len(raw_df)} raw rows from CSV.")

    # ── Step 2: Validate ─────────────────────────────────────
    accepted_df, rejected_df = validate(raw_df)
    print(f"  [2/3] Validation done — {len(accepted_df)} accepted, {len(rejected_df)} rejected.")

    if accepted_df.empty:
        print("  No valid rows to ingest. Exiting ETL pipeline.")
        return 0

    # ── Step 3: Normalize ─────────────────────────────────────
    normalized_df = normalize(accepted_df)
    print(f"  [3/3] Normalization done — {len(normalized_df)} rows normalized.\n")

    # ── Step 4: Deduplicate (patient_id + recorded_at) ────────
    before_dedup = len(normalized_df)
    normalized_df = normalized_df.drop_duplicates(
        subset=["patient_id", "recorded_at"]
    ).reset_index(drop=True)
    dupes_removed = before_dedup - len(normalized_df)
    if dupes_removed:
        print(f"  Removed {dupes_removed} duplicate row(s) before insert.")

    # ── Step 5: Batch-insert with executemany ─────────────────
    records = [
        (
            int(row.patient_id),
            row.recorded_at,
            int(row.heart_rate),
            int(row.blood_pressure_systolic),
            int(row.blood_pressure_diastolic),
            float(row.temperature_celsius),
            int(row.spo2_percent),
            int(row.respiratory_rate),
        )
        for row in normalized_df.itertuples(index=False)
    ]

    ingested = 0
    try:
        with get_db_cursor(commit=True) as cur:
            cur.executemany(INSERT_SQL, records)
            ingested = cur.rowcount if cur.rowcount != -1 else len(records)
    except Exception as exc:
        logger.error("Database insertion failed: %s", exc)
        raise

    print(f"  ✓ Ingested {ingested} records into vitals table.")
    print(f"{'═' * 60}\n")
    return ingested


if __name__ == "__main__":
    init_pool()
    ingest()
