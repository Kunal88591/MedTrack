"""
routers/vitals.py — Vitals recording, time-series retrieval, and aggregation.

All queries use %s-style parameterized SQL via psycopg2.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.database import get_db_cursor
from app.models.schemas import VitalsCreate, VitalsResponse, VitalsAggregate, MessageResponse

router = APIRouter()
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# POST /vitals — record a new vitals entry
# ─────────────────────────────────────────────────────────────
@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record a new vitals measurement for a patient",
)
def create_vitals(payload: VitalsCreate):
    # Verify patient exists
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM patients WHERE id = %s", (payload.patient_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with id={payload.patient_id} not found.",
            )

    sql = """
        INSERT INTO vitals
            (patient_id, recorded_at, heart_rate, blood_pressure_systolic,
             blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """
    params = (
        payload.patient_id,
        payload.recorded_at,
        payload.heart_rate,
        payload.blood_pressure_systolic,
        payload.blood_pressure_diastolic,
        payload.temperature_celsius,
        payload.spo2_percent,
        payload.respiratory_rate,
    )
    with get_db_cursor(commit=True) as cur:
        cur.execute(sql, params)
        new_id = cur.fetchone()[0]

    logger.info("Recorded vitals id=%d for patient_id=%d", new_id, payload.patient_id)
    return MessageResponse(message="Vitals recorded successfully.", id=new_id)


# ─────────────────────────────────────────────────────────────
# GET /vitals/range — time-series retrieval between two timestamps
# ─────────────────────────────────────────────────────────────
@router.get(
    "/range",
    response_model=List[VitalsResponse],
    summary="Time-series vitals retrieval for a patient between two timestamps",
)
def get_vitals_range(
    patient_id: int = Query(..., gt=0, description="Patient ID"),
    from_ts: datetime = Query(..., alias="from", description="Start timestamp (ISO 8601)"),
    to_ts:   datetime = Query(..., alias="to",   description="End timestamp (ISO 8601)"),
):
    if from_ts >= to_ts:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="'from' timestamp must be earlier than 'to' timestamp.",
        )

    # Verify patient exists
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM patients WHERE id = %s", (patient_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with id={patient_id} not found.",
            )

    sql = """
        SELECT
            id, patient_id, recorded_at,
            heart_rate, blood_pressure_systolic, blood_pressure_diastolic,
            temperature_celsius, spo2_percent, respiratory_rate
        FROM vitals
        WHERE patient_id = %s
          AND recorded_at >= %s
          AND recorded_at <= %s
        ORDER BY recorded_at ASC
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (patient_id, from_ts, to_ts))
        rows = cur.fetchall()

    return [_map_vitals_row(r) for r in rows]


# ─────────────────────────────────────────────────────────────
# GET /vitals/aggregate — avg/min/max of all vital signs
# ─────────────────────────────────────────────────────────────
@router.get(
    "/aggregate",
    response_model=VitalsAggregate,
    summary="Aggregate statistics (avg/min/max) for all vitals of a patient",
)
def get_vitals_aggregate(
    patient_id: int = Query(..., gt=0, description="Patient ID"),
):
    # Verify patient exists
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM patients WHERE id = %s", (patient_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with id={patient_id} not found.",
            )

    sql = """
        SELECT
            COUNT(*)                            AS total_readings,
            ROUND(AVG(heart_rate)::NUMERIC, 2)                     AS avg_hr,
            MIN(heart_rate)                     AS min_hr,
            MAX(heart_rate)                     AS max_hr,
            ROUND(AVG(blood_pressure_systolic)::NUMERIC, 2)        AS avg_bps,
            MIN(blood_pressure_systolic)        AS min_bps,
            MAX(blood_pressure_systolic)        AS max_bps,
            ROUND(AVG(blood_pressure_diastolic)::NUMERIC, 2)       AS avg_bpd,
            MIN(blood_pressure_diastolic)       AS min_bpd,
            MAX(blood_pressure_diastolic)       AS max_bpd,
            ROUND(AVG(temperature_celsius)::NUMERIC, 2)            AS avg_temp,
            MIN(temperature_celsius)            AS min_temp,
            MAX(temperature_celsius)            AS max_temp,
            ROUND(AVG(spo2_percent)::NUMERIC, 2)                   AS avg_spo2,
            MIN(spo2_percent)                   AS min_spo2,
            MAX(spo2_percent)                   AS max_spo2,
            ROUND(AVG(respiratory_rate)::NUMERIC, 2)               AS avg_rr,
            MIN(respiratory_rate)               AS min_rr,
            MAX(respiratory_rate)               AS max_rr
        FROM vitals
        WHERE patient_id = %s
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (patient_id,))
        row = cur.fetchone()

    total = int(row[0]) if row[0] else 0

    def _f(val) -> Optional[float]:
        return float(val) if val is not None else None

    return VitalsAggregate(
        patient_id=patient_id,
        total_readings=total,
        avg_heart_rate=_f(row[1]),
        min_heart_rate=_f(row[2]),
        max_heart_rate=_f(row[3]),
        avg_blood_pressure_systolic=_f(row[4]),
        min_blood_pressure_systolic=_f(row[5]),
        max_blood_pressure_systolic=_f(row[6]),
        avg_blood_pressure_diastolic=_f(row[7]),
        min_blood_pressure_diastolic=_f(row[8]),
        max_blood_pressure_diastolic=_f(row[9]),
        avg_temperature_celsius=_f(row[10]),
        min_temperature_celsius=_f(row[11]),
        max_temperature_celsius=_f(row[12]),
        avg_spo2_percent=_f(row[13]),
        min_spo2_percent=_f(row[14]),
        max_spo2_percent=_f(row[15]),
        avg_respiratory_rate=_f(row[16]),
        min_respiratory_rate=_f(row[17]),
        max_respiratory_rate=_f(row[18]),
    )


# ─────────────────────────────────────────────────────────────
# Helper
# ─────────────────────────────────────────────────────────────
def _map_vitals_row(row) -> VitalsResponse:
    return VitalsResponse(
        id=row[0],
        patient_id=row[1],
        recorded_at=row[2],
        heart_rate=row[3],
        blood_pressure_systolic=row[4],
        blood_pressure_diastolic=row[5],
        temperature_celsius=float(row[6]),
        spo2_percent=row[7],
        respiratory_rate=row[8],
    )
