-- Migration 003: Create vitals table
-- Depends on: 002_create_patients.sql

CREATE TABLE IF NOT EXISTS vitals (
    id                          SERIAL PRIMARY KEY,
    patient_id                  INTEGER         NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    recorded_at                 TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    heart_rate                  SMALLINT        NOT NULL CHECK (heart_rate BETWEEN 20 AND 300),
    blood_pressure_systolic     SMALLINT        NOT NULL CHECK (blood_pressure_systolic BETWEEN 50 AND 300),
    blood_pressure_diastolic    SMALLINT        NOT NULL CHECK (blood_pressure_diastolic BETWEEN 20 AND 200),
    temperature_celsius         NUMERIC(4,1)    NOT NULL CHECK (temperature_celsius BETWEEN 30.0 AND 45.0),
    spo2_percent                SMALLINT        NOT NULL CHECK (spo2_percent BETWEEN 0 AND 100),
    respiratory_rate            SMALLINT        NOT NULL CHECK (respiratory_rate BETWEEN 5 AND 60),

    CONSTRAINT chk_bp_systolic_gt_diastolic
        CHECK (blood_pressure_systolic > blood_pressure_diastolic)
);

-- Performance indexes for time-series queries
CREATE INDEX IF NOT EXISTS idx_vitals_patient_id    ON vitals (patient_id);
CREATE INDEX IF NOT EXISTS idx_vitals_recorded_at   ON vitals (recorded_at DESC);
CREATE INDEX IF NOT EXISTS idx_vitals_patient_time  ON vitals (patient_id, recorded_at DESC);
