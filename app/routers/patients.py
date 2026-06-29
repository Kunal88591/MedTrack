"""
routers/patients.py — Patient CRUD and sub-resource endpoints.

All queries use %s-style parameterized SQL via psycopg2 (SQL-injection safe).
"""

from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status
from psycopg2.extras import RealDictCursor

from app.database import get_db_cursor
from app.models.schemas import (
    PatientCreate,
    PatientResponse,
    VitalsResponse,
    TreatmentEventResponse,
    MessageResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# GET /patients — list all patients with provider name (JOIN)
# ─────────────────────────────────────────────────────────────
@router.get(
    "",
    response_model=List[PatientResponse],
    summary="List all patients (includes provider name via JOIN)",
)
def list_patients():
    """
    Returns all patients joined with their provider's name.
    Uses an INNER JOIN — ensures every patient has a valid provider.
    """
    sql = """
        SELECT
            p.id,
            p.name,
            p.age,
            p.gender,
            p.blood_group,
            p.provider_id,
            pr.name AS provider_name,
            p.admission_date,
            p.discharge_date,
            p.created_at
        FROM patients p
        INNER JOIN providers pr ON pr.id = p.provider_id
        ORDER BY p.created_at DESC
    """
    with get_db_cursor() as cur:
        cur.execute(sql)
        rows = cur.fetchall()

    if rows is None:
        return []

    result = []
    for row in rows:
        result.append(PatientResponse(
            id=row[0],
            name=row[1],
            age=row[2],
            gender=row[3],
            blood_group=row[4],
            provider_id=row[5],
            provider_name=row[6],
            admission_date=row[7],
            discharge_date=row[8],
            created_at=row[9],
        ))
    return result


# ─────────────────────────────────────────────────────────────
# GET /patients/{id} — single patient detail
# ─────────────────────────────────────────────────────────────
@router.get(
    "/{patient_id}",
    response_model=PatientResponse,
    summary="Get a single patient by ID",
)
def get_patient(patient_id: int):
    sql = """
        SELECT
            p.id,
            p.name,
            p.age,
            p.gender,
            p.blood_group,
            p.provider_id,
            pr.name AS provider_name,
            p.admission_date,
            p.discharge_date,
            p.created_at
        FROM patients p
        INNER JOIN providers pr ON pr.id = p.provider_id
        WHERE p.id = %s
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (patient_id,))
        row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with id={patient_id} not found.",
        )

    return PatientResponse(
        id=row[0],
        name=row[1],
        age=row[2],
        gender=row[3],
        blood_group=row[4],
        provider_id=row[5],
        provider_name=row[6],
        admission_date=row[7],
        discharge_date=row[8],
        created_at=row[9],
    )


# ─────────────────────────────────────────────────────────────
# POST /patients — create a patient
# ─────────────────────────────────────────────────────────────
@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new patient record",
)
def create_patient(payload: PatientCreate):
    # Verify the provider exists before inserting
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM providers WHERE id = %s", (payload.provider_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Provider with id={payload.provider_id} not found.",
            )

    sql = """
        INSERT INTO patients
            (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """
    params = (
        payload.name,
        payload.age,
        payload.gender,
        payload.blood_group,
        payload.provider_id,
        payload.admission_date,
        payload.discharge_date,
    )
    with get_db_cursor(commit=True) as cur:
        cur.execute(sql, params)
        new_id = cur.fetchone()[0]

    logger.info("Created patient id=%d name=%s", new_id, payload.name)
    return MessageResponse(message="Patient created successfully.", id=new_id)


# ─────────────────────────────────────────────────────────────
# GET /patients/{id}/vitals — all vitals ordered by recorded_at DESC
# ─────────────────────────────────────────────────────────────
@router.get(
    "/{patient_id}/vitals",
    response_model=List[VitalsResponse],
    summary="All vitals for a patient, ordered by time (newest first)",
)
def get_patient_vitals(patient_id: int):
    _assert_patient_exists(patient_id)

    sql = """
        SELECT
            id, patient_id, recorded_at,
            heart_rate, blood_pressure_systolic, blood_pressure_diastolic,
            temperature_celsius, spo2_percent, respiratory_rate
        FROM vitals
        WHERE patient_id = %s
        ORDER BY recorded_at DESC
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (patient_id,))
        rows = cur.fetchall()

    return [_map_vitals_row(r) for r in rows]


# ─────────────────────────────────────────────────────────────
# GET /patients/{id}/vitals/latest — most recent vitals row
# ─────────────────────────────────────────────────────────────
@router.get(
    "/{patient_id}/vitals/latest",
    response_model=VitalsResponse,
    summary="Most recent vitals reading for a patient",
)
def get_patient_latest_vitals(patient_id: int):
    _assert_patient_exists(patient_id)

    sql = """
        SELECT
            id, patient_id, recorded_at,
            heart_rate, blood_pressure_systolic, blood_pressure_diastolic,
            temperature_celsius, spo2_percent, respiratory_rate
        FROM vitals
        WHERE patient_id = %s
        ORDER BY recorded_at DESC
        LIMIT 1
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (patient_id,))
        row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No vitals recorded for patient id={patient_id}.",
        )
    return _map_vitals_row(row)


# ─────────────────────────────────────────────────────────────
# GET /patients/{id}/treatments — all treatment events
# ─────────────────────────────────────────────────────────────
@router.get(
    "/{patient_id}/treatments",
    response_model=List[TreatmentEventResponse],
    summary="All treatment events for a patient",
)
def get_patient_treatments(patient_id: int):
    _assert_patient_exists(patient_id)

    sql = """
        SELECT
            id, patient_id, provider_id, event_type, description,
            medication, dosage, administered_at, outcome, created_at
        FROM treatment_events
        WHERE patient_id = %s
        ORDER BY administered_at DESC
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (patient_id,))
        rows = cur.fetchall()

    return [_map_treatment_row(r) for r in rows]


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def _assert_patient_exists(patient_id: int) -> None:
    """Raise 404 if the patient does not exist."""
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM patients WHERE id = %s", (patient_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with id={patient_id} not found.",
            )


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


def _map_treatment_row(row) -> TreatmentEventResponse:
    return TreatmentEventResponse(
        id=row[0],
        patient_id=row[1],
        provider_id=row[2],
        event_type=row[3],
        description=row[4],
        medication=row[5],
        dosage=row[6],
        administered_at=row[7],
        outcome=row[8],
        created_at=row[9],
    )
