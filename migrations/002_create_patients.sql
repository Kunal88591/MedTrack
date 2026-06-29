-- Migration 002: Create patients table
-- Depends on: 001_create_providers.sql

CREATE TABLE IF NOT EXISTS patients (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(150)    NOT NULL,
    age             SMALLINT        NOT NULL CHECK (age BETWEEN 0 AND 150),
    gender          VARCHAR(20)     NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    blood_group     VARCHAR(5)      NOT NULL CHECK (blood_group IN ('A+','A-','B+','B-','AB+','AB-','O+','O-')),
    provider_id     INTEGER         NOT NULL REFERENCES providers(id) ON DELETE CASCADE,
    admission_date  DATE            NOT NULL,
    discharge_date  DATE,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_discharge_after_admission
        CHECK (discharge_date IS NULL OR discharge_date >= admission_date)
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_patients_provider_id ON patients (provider_id);
CREATE INDEX IF NOT EXISTS idx_patients_admission_date ON patients (admission_date);
CREATE INDEX IF NOT EXISTS idx_patients_name ON patients (name);
