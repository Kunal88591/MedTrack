"""
routers/treatments.py — Treatment event creation and reporting.

All queries use %s-style parameterized SQL via psycopg2.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException, Query, status

from app.database import get_db_cursor
from app.models.schemas import (
    TreatmentEventCreate,
    TreatmentEventResponse,
    TreatmentSummaryItem,
    MessageResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# POST /treatments — log a treatment event
# ─────────────────────────────────────────────────────────────
@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Log a new treatment event for a patient",
)
def create_treatment(payload: TreatmentEventCreate):
    # Verify patient exists
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM patients WHERE id = %s", (payload.patient_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with id={payload.patient_id} not found.",
            )

    # Verify provider exists
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM providers WHERE id = %s", (payload.provider_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Provider with id={payload.provider_id} not found.",
            )

    sql = """
        INSERT INTO treatment_events
            (patient_id, provider_id, event_type, description,
             medication, dosage, administered_at, outcome)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """
    params = (
        payload.patient_id,
        payload.provider_id,
        payload.event_type,
        payload.description,
        payload.medication,
        payload.dosage,
        payload.administered_at,
        payload.outcome,
    )
    with get_db_cursor(commit=True) as cur:
        cur.execute(sql, params)
        new_id = cur.fetchone()[0]

    logger.info(
        "Logged treatment event id=%d type=%s for patient_id=%d",
        new_id,
        payload.event_type,
        payload.patient_id,
    )
    return MessageResponse(message="Treatment event logged successfully.", id=new_id)


# ─────────────────────────────────────────────────────────────
# GET /treatments/summary — count of events by type in a time range
# ─────────────────────────────────────────────────────────────
@router.get(
    "/summary",
    response_model=List[TreatmentSummaryItem],
    summary="Count of treatment events grouped by type within a date range",
)
def get_treatment_summary(
    from_ts: datetime = Query(..., alias="from", description="Start timestamp (ISO 8601)"),
    to_ts:   datetime = Query(..., alias="to",   description="End timestamp (ISO 8601)"),
):
    if from_ts >= to_ts:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="'from' timestamp must be earlier than 'to' timestamp.",
        )

    sql = """
        SELECT
            event_type,
            COUNT(*) AS total_count
        FROM treatment_events
        WHERE administered_at >= %s
          AND administered_at <= %s
        GROUP BY event_type
        ORDER BY total_count DESC
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (from_ts, to_ts))
        rows = cur.fetchall()

    return [TreatmentSummaryItem(event_type=r[0], total_count=int(r[1])) for r in rows]
