"""
schemas.py — Pydantic v2 models for request/response validation.

Covers all four domain entities: Provider, Patient, Vitals, TreatmentEvent.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator, model_validator


# ─────────────────────────────────────────────────────────────
# PROVIDER
# ─────────────────────────────────────────────────────────────

class ProviderBase(BaseModel):
    name:                 str = Field(..., min_length=2, max_length=150)
    specialty:            str = Field(..., min_length=2, max_length=100)
    hospital_affiliation: str = Field(..., min_length=2, max_length=200)


class ProviderCreate(ProviderBase):
    pass


class ProviderResponse(ProviderBase):
    id:         int
    created_at: datetime

    model_config = {"from_attributes": True}


class ProviderWithPatientCount(ProviderResponse):
    patient_count: int


# ─────────────────────────────────────────────────────────────
# PATIENT
# ─────────────────────────────────────────────────────────────

VALID_GENDERS      = {"Male", "Female", "Other"}
VALID_BLOOD_GROUPS = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}


class PatientBase(BaseModel):
    name:           str       = Field(..., min_length=2, max_length=150)
    age:            int       = Field(..., ge=0, le=150)
    gender:         str       = Field(...)
    blood_group:    str       = Field(...)
    provider_id:    int       = Field(..., gt=0)
    admission_date: date
    discharge_date: Optional[date] = None

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, v: str) -> str:
        if v not in VALID_GENDERS:
            raise ValueError(f"gender must be one of {VALID_GENDERS}")
        return v

    @field_validator("blood_group")
    @classmethod
    def validate_blood_group(cls, v: str) -> str:
        if v not in VALID_BLOOD_GROUPS:
            raise ValueError(f"blood_group must be one of {VALID_BLOOD_GROUPS}")
        return v

    @model_validator(mode="after")
    def discharge_after_admission(self) -> "PatientBase":
        if self.discharge_date and self.discharge_date < self.admission_date:
            raise ValueError("discharge_date cannot be before admission_date")
        return self


class PatientCreate(PatientBase):
    pass


class PatientResponse(PatientBase):
    id:            int
    created_at:    datetime
    provider_name: Optional[str] = None  # populated via JOIN

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────
# VITALS
# ─────────────────────────────────────────────────────────────

class VitalsBase(BaseModel):
    patient_id:                 int           = Field(..., gt=0)
    recorded_at:                datetime
    heart_rate:                 int           = Field(..., ge=20, le=300)
    blood_pressure_systolic:    int           = Field(..., ge=50, le=300)
    blood_pressure_diastolic:   int           = Field(..., ge=20, le=200)
    temperature_celsius:        float         = Field(..., ge=30.0, le=45.0)
    spo2_percent:               int           = Field(..., ge=0,  le=100)
    respiratory_rate:           int           = Field(..., ge=5,  le=60)

    @model_validator(mode="after")
    def systolic_gt_diastolic(self) -> "VitalsBase":
        if self.blood_pressure_systolic <= self.blood_pressure_diastolic:
            raise ValueError("blood_pressure_systolic must be greater than blood_pressure_diastolic")
        return self


class VitalsCreate(VitalsBase):
    pass


class VitalsResponse(VitalsBase):
    id: int

    model_config = {"from_attributes": True}


class VitalsAggregate(BaseModel):
    patient_id:                      int
    avg_heart_rate:                  Optional[float]
    min_heart_rate:                  Optional[float]
    max_heart_rate:                  Optional[float]
    avg_blood_pressure_systolic:     Optional[float]
    min_blood_pressure_systolic:     Optional[float]
    max_blood_pressure_systolic:     Optional[float]
    avg_blood_pressure_diastolic:    Optional[float]
    min_blood_pressure_diastolic:    Optional[float]
    max_blood_pressure_diastolic:    Optional[float]
    avg_temperature_celsius:         Optional[float]
    min_temperature_celsius:         Optional[float]
    max_temperature_celsius:         Optional[float]
    avg_spo2_percent:                Optional[float]
    min_spo2_percent:                Optional[float]
    max_spo2_percent:                Optional[float]
    avg_respiratory_rate:            Optional[float]
    min_respiratory_rate:            Optional[float]
    max_respiratory_rate:            Optional[float]
    total_readings:                  int


# ─────────────────────────────────────────────────────────────
# TREATMENT EVENT
# ─────────────────────────────────────────────────────────────

VALID_EVENT_TYPES = {
    "Diagnosis", "Medication", "Procedure", "Lab Test",
    "Imaging", "Consultation", "Discharge", "Emergency", "Follow-up",
}
VALID_OUTCOMES = {
    "Stable", "Improved", "Deteriorated", "Critical",
    "Discharged", "Deceased", "Pending",
}


class TreatmentEventBase(BaseModel):
    patient_id:     int           = Field(..., gt=0)
    provider_id:    int           = Field(..., gt=0)
    event_type:     str
    description:    str           = Field(..., min_length=5)
    medication:     Optional[str] = None
    dosage:         Optional[str] = None
    administered_at: datetime
    outcome:        Optional[str] = None

    @field_validator("event_type")
    @classmethod
    def validate_event_type(cls, v: str) -> str:
        if v not in VALID_EVENT_TYPES:
            raise ValueError(f"event_type must be one of {VALID_EVENT_TYPES}")
        return v

    @field_validator("outcome")
    @classmethod
    def validate_outcome(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_OUTCOMES:
            raise ValueError(f"outcome must be one of {VALID_OUTCOMES}")
        return v


class TreatmentEventCreate(TreatmentEventBase):
    pass


class TreatmentEventResponse(TreatmentEventBase):
    id:         int
    created_at: datetime

    model_config = {"from_attributes": True}


class TreatmentSummaryItem(BaseModel):
    event_type:  str
    total_count: int


# ─────────────────────────────────────────────────────────────
# GENERIC RESPONSES
# ─────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    db:     str


class MessageResponse(BaseModel):
    message: str
    id:      Optional[int] = None
