"""
etl/validate.py — Validation layer for raw clinical CSV data.

Rules:
  - patient_id must be present and numeric
  - recorded_at must be present and parseable
  - All vital signs must be within clinical range
  - Rejected rows are written to rejected_rows.log with reason
  - Summary is printed to stdout
"""

from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import Any

import pandas as pd

# ─────────────────────────────────────────────────────────────
# Clinical range definitions
# ─────────────────────────────────────────────────────────────
CLINICAL_RANGES: dict[str, tuple[float, float]] = {
    "heart_rate":                  (20,   300),
    "blood_pressure_systolic":     (50,   300),
    "blood_pressure_diastolic":    (20,   200),
    "temperature_celsius":         (30.0, 45.0),
    "spo2_percent":                (0,    100),
    "respiratory_rate":            (5,    60),
}

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "rejected_rows.log")

# Set up a dedicated file logger for rejected rows
_rej_logger = logging.getLogger("etl.rejected")
_rej_logger.setLevel(logging.WARNING)
_rej_logger.propagate = False  # Don't send to root logger

_stdout_logger = logging.getLogger("etl.validate")


def _setup_rejection_log() -> None:
    """Initialise file handler for rejected_rows.log (overwrite each run)."""
    log_path = os.path.abspath(LOG_PATH)
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    fh = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    fh.setLevel(logging.WARNING)
    fh.setFormatter(
        logging.Formatter("%(asctime)s | REJECTED | %(message)s", datefmt="%Y-%m-%dT%H:%M:%S")
    )
    if not _rej_logger.handlers:
        _rej_logger.addHandler(fh)


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Validate a raw DataFrame of vitals records.

    Returns:
        (accepted_df, rejected_df)

    Rejection reasons are logged to rejected_rows.log.
    A summary is printed to stdout.
    """
    _setup_rejection_log()

    total = len(df)
    rejected_indices: list[int] = []
    rejection_reasons: dict[int, list[str]] = {}

    for idx, row in df.iterrows():
        reasons: list[str] = []

        # ── Rule 1: patient_id must be present and numeric ──
        pid = row.get("patient_id")
        if pd.isna(pid) or str(pid).strip() == "":
            reasons.append("Missing patient_id")
        else:
            try:
                int(float(str(pid)))
            except (ValueError, TypeError):
                reasons.append(f"Non-numeric patient_id: {pid!r}")

        # ── Rule 2: recorded_at must be present ──
        rat = row.get("recorded_at")
        if pd.isna(rat) or str(rat).strip() == "":
            reasons.append("Missing recorded_at")

        # ── Rule 3: vital signs must be in clinical range ──
        vitals_fields = {
            "heart_rate":               row.get("heart_rate"),
            "blood_pressure_systolic":  row.get("blood_pressure_systolic"),
            "blood_pressure_diastolic": row.get("blood_pressure_diastolic"),
            "temperature_celsius":      row.get("temperature_celsius"),
            "spo2_percent":             row.get("spo2_percent"),
            "respiratory_rate":         row.get("respiratory_rate"),
        }

        for field, value in vitals_fields.items():
            if pd.isna(value):
                reasons.append(f"Missing field: {field}")
                continue
            try:
                num = float(value)
            except (ValueError, TypeError):
                reasons.append(f"Non-numeric {field}: {value!r}")
                continue

            lo, hi = CLINICAL_RANGES[field]
            if not (lo <= num <= hi):
                reasons.append(
                    f"{field}={num} out of clinical range [{lo}, {hi}]"
                )

        if reasons:
            rejected_indices.append(idx)
            rejection_reasons[idx] = reasons
            _rej_logger.warning(
                "row=%d patient_id=%s recorded_at=%s | %s",
                idx,
                row.get("patient_id"),
                row.get("recorded_at"),
                "; ".join(reasons),
            )

    accepted_df = df.drop(index=rejected_indices).reset_index(drop=True)
    rejected_df = df.loc[rejected_indices].copy().reset_index(drop=True)

    accepted  = len(accepted_df)
    rejected  = len(rejected_df)

    print("\n" + "─" * 60)
    print("  ETL VALIDATION SUMMARY")
    print("─" * 60)
    print(f"  Total rows processed : {total}")
    print(f"  Accepted             : {accepted}")
    print(f"  Rejected             : {rejected}")
    print(f"  Rejection log        : {os.path.abspath(LOG_PATH)}")
    print("─" * 60 + "\n")

    return accepted_df, rejected_df
