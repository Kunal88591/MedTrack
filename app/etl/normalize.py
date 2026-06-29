"""
etl/normalize.py — Normalization layer for validated clinical CSV data.

Transformations applied:
  1. Standardize all date/time strings to ISO 8601 (YYYY-MM-DD HH:MM:SS)
  2. Strip and Title-Case all name fields
  3. Split "120/80" blood pressure string into separate systolic / diastolic integers
  4. Fill missing non-critical fields with sensible defaults
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Optional

import pandas as pd
import numpy as np

logger = logging.getLogger("etl.normalize")

# Ordered list of date formats to attempt — covers all formats in the CSV
DATE_FORMATS = [
    "%Y-%m-%d %H:%M:%S",   # ISO 8601 with time
    "%Y-%m-%dT%H:%M:%S",   # ISO 8601 T-separator
    "%Y-%m-%d %H:%M",      # ISO date + HH:MM
    "%Y-%m-%d",            # ISO date only
    "%d/%m/%Y %H:%M",      # DD/MM/YYYY HH:MM  (most ambiguous — try before MM-DD)
    "%d/%m/%Y",
    "%m-%d-%Y %H:%M",      # MM-DD-YYYY HH:MM
    "%m-%d-%Y",
    "%m/%d/%Y %H:%M",
    "%m/%d/%Y",
]

DEFAULT_TEMPERATURE = 37.0
DEFAULT_RESPIRATORY_RATE = 16
DEFAULT_OUTCOME = None


# ─────────────────────────────────────────────────────────────
# Date parsing
# ─────────────────────────────────────────────────────────────

def _parse_date(value: str) -> Optional[str]:
    """
    Try every known format against `value`.
    Returns ISO 8601 string "YYYY-MM-DD HH:MM:SS" or None on failure.
    """
    value = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            dt = datetime.strptime(value, fmt)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
    logger.warning("Could not parse date value: %r", value)
    return None


# ─────────────────────────────────────────────────────────────
# Blood pressure parsing
# ─────────────────────────────────────────────────────────────

_BP_PATTERN = re.compile(r"^(\d{2,3})\s*/\s*(\d{2,3})$")


def _parse_blood_pressure(bp_str: str) -> tuple[Optional[int], Optional[int]]:
    """
    Parse "120/80" → (120, 80).
    Returns (None, None) if unparseable.
    """
    if pd.isna(bp_str) or str(bp_str).strip() == "":
        return None, None
    match = _BP_PATTERN.match(str(bp_str).strip())
    if match:
        return int(match.group(1)), int(match.group(2))
    logger.warning("Could not parse blood pressure value: %r", bp_str)
    return None, None


# ─────────────────────────────────────────────────────────────
# Main normalization entry point
# ─────────────────────────────────────────────────────────────

def normalize(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize a validated DataFrame.

    Returns a new DataFrame ready for database insertion with columns:
      patient_id, recorded_at, heart_rate, blood_pressure_systolic,
      blood_pressure_diastolic, temperature_celsius, spo2_percent,
      respiratory_rate
    """
    df = df.copy()

    # ── 1. Normalize recorded_at to ISO 8601 ──────────────────
    df["recorded_at"] = df["recorded_at"].apply(
        lambda v: _parse_date(v) if not pd.isna(v) else None
    )

    # Drop rows where date normalization still failed (shouldn't happen post-validate)
    before = len(df)
    df = df[df["recorded_at"].notna()].copy()
    dropped = before - len(df)
    if dropped:
        logger.warning("Dropped %d rows with unparseable recorded_at after validation.", dropped)

    # ── 2. Normalize patient_id to integer ────────────────────
    df["patient_id"] = df["patient_id"].apply(lambda v: int(float(str(v))))

    # ── 3. Title-case name fields ─────────────────────────────
    if "patient_name" in df.columns:
        df["patient_name"] = df["patient_name"].apply(
            lambda v: str(v).strip().title() if not pd.isna(v) else v
        )

    # ── 4. Parse blood pressure string → separate columns ─────
    bp_parsed = df["blood_pressure"].apply(_parse_blood_pressure)
    df["blood_pressure_systolic"]  = bp_parsed.apply(lambda t: t[0])
    df["blood_pressure_diastolic"] = bp_parsed.apply(lambda t: t[1])

    # ── 5. Cast numeric vitals ────────────────────────────────
    df["heart_rate"]       = pd.to_numeric(df["heart_rate"],       errors="coerce")
    df["temperature_celsius"] = pd.to_numeric(df["temperature_celsius"], errors="coerce")
    df["spo2_percent"]     = pd.to_numeric(df["spo2_percent"],     errors="coerce")
    df["respiratory_rate"] = pd.to_numeric(df["respiratory_rate"], errors="coerce")

    # ── 6. Fill missing non-critical fields with defaults ─────
    df["temperature_celsius"] = df["temperature_celsius"].fillna(DEFAULT_TEMPERATURE)
    df["respiratory_rate"]    = df["respiratory_rate"].fillna(DEFAULT_RESPIRATORY_RATE)

    # ── 7. Cast to appropriate types ──────────────────────────
    df["heart_rate"]                 = df["heart_rate"].astype(int)
    df["blood_pressure_systolic"]    = df["blood_pressure_systolic"].astype(int)
    df["blood_pressure_diastolic"]   = df["blood_pressure_diastolic"].astype(int)
    df["temperature_celsius"]        = df["temperature_celsius"].astype(float).round(1)
    df["spo2_percent"]               = df["spo2_percent"].astype(int)
    df["respiratory_rate"]           = df["respiratory_rate"].astype(int)

    # ── 8. Select only the columns needed for vitals INSERT ───
    output_cols = [
        "patient_id",
        "recorded_at",
        "heart_rate",
        "blood_pressure_systolic",
        "blood_pressure_diastolic",
        "temperature_celsius",
        "spo2_percent",
        "respiratory_rate",
    ]
    df = df[output_cols].reset_index(drop=True)

    logger.info("Normalization complete. %d rows ready for ingestion.", len(df))
    return df
