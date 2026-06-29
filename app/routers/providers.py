"""
routers/providers.py — Provider listing and provider-patient associations.

All queries use %s-style parameterized SQL via psycopg2.
"""

from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status

from app.database import get_db_cursor
from app.models.schemas import (
    ProviderCreate,
    ProviderResponse,
    ProviderWithPatientCount,
    PatientResponse,
    MessageResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# GET /providers — list all providers with patient count (GROUP BY)
# ─────────────────────────────────────────────────────────────
@router.get(
    "",
    response_model=List[ProviderWithPatientCount],
    summary="List all providers with their total patient count",
)
def list_providers():
    """
    Returns every provider with a calculated patient_count using
    a LEFT JOIN + GROUP BY so providers with 0 patients are also included.
    """
    sql = """
        SELECT
            pr.id,
            pr.name,
            pr.specialty,
            pr.hospital_affiliation,
            pr.created_at,
            COUNT(p.id) AS patient_count
        FROM providers pr
        LEFT JOIN patients p ON p.provider_id = pr.id
        GROUP BY pr.id, pr.name, pr.specialty, pr.hospital_affiliation, pr.created_at
        ORDER BY patient_count DESC, pr.name ASC
    """
    with get_db_cursor() as cur:
        cur.execute(sql)
        rows = cur.fetchall()

    return [
        ProviderWithPatientCount(
            id=r[0],
            name=r[1],
            specialty=r[2],
            hospital_affiliation=r[3],
            created_at=r[4],
            patient_count=int(r[5]),
        )
        for r in rows
    ]


# ─────────────────────────────────────────────────────────────
# GET /providers/{id}/patients — all patients under a provider
# ─────────────────────────────────────────────────────────────
@router.get(
    "/{provider_id}/patients",
    response_model=List[PatientResponse],
    summary="List all patients assigned to a specific provider",
)
def get_provider_patients(provider_id: int):
    # Verify provider exists
    with get_db_cursor() as cur:
        cur.execute("SELECT id FROM providers WHERE id = %s", (provider_id,))
        if cur.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Provider with id={provider_id} not found.",
            )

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
        WHERE p.provider_id = %s
        ORDER BY p.admission_date DESC
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (provider_id,))
        rows = cur.fetchall()

    return [
        PatientResponse(
            id=r[0],
            name=r[1],
            age=r[2],
            gender=r[3],
            blood_group=r[4],
            provider_id=r[5],
            provider_name=r[6],
            admission_date=r[7],
            discharge_date=r[8],
            created_at=r[9],
        )
        for r in rows
    ]


# ─────────────────────────────────────────────────────────────
# POST /providers — create a new provider
# ─────────────────────────────────────────────────────────────
@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new healthcare provider",
)
def create_provider(payload: ProviderCreate):
    sql = """
        INSERT INTO providers (name, specialty, hospital_affiliation)
        VALUES (%s, %s, %s)
        RETURNING id
    """
    params = (payload.name, payload.specialty, payload.hospital_affiliation)
    with get_db_cursor(commit=True) as cur:
        cur.execute(sql, params)
        new_id = cur.fetchone()[0]

    logger.info("Created provider id=%d name=%s", new_id, payload.name)
    return MessageResponse(message="Provider created successfully.", id=new_id)


# ─────────────────────────────────────────────────────────────
# GET /providers/{id} — single provider detail
# ─────────────────────────────────────────────────────────────
@router.get(
    "/{provider_id}",
    response_model=ProviderResponse,
    summary="Get a single provider by ID",
)
def get_provider(provider_id: int):
    sql = """
        SELECT id, name, specialty, hospital_affiliation, created_at
        FROM providers
        WHERE id = %s
    """
    with get_db_cursor() as cur:
        cur.execute(sql, (provider_id,))
        row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Provider with id={provider_id} not found.",
        )

    return ProviderResponse(
        id=row[0],
        name=row[1],
        specialty=row[2],
        hospital_affiliation=row[3],
        created_at=row[4],
    )
