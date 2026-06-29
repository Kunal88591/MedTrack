-- Migration 004: Create treatment_events table
-- Depends on: 002_create_patients.sql, 001_create_providers.sql

CREATE TABLE IF NOT EXISTS treatment_events (
    id              SERIAL PRIMARY KEY,
    patient_id      INTEGER         NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    provider_id     INTEGER         NOT NULL REFERENCES providers(id) ON DELETE CASCADE,
    event_type      VARCHAR(100)    NOT NULL CHECK (
                        event_type IN (
                            'Diagnosis', 'Medication', 'Procedure', 'Lab Test',
                            'Imaging', 'Consultation', 'Discharge', 'Emergency', 'Follow-up'
                        )
                    ),
    description     TEXT            NOT NULL,
    medication      VARCHAR(200),
    dosage          VARCHAR(100),
    administered_at TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    outcome         VARCHAR(50)     CHECK (
                        outcome IN ('Stable', 'Improved', 'Deteriorated', 'Critical', 'Discharged', 'Deceased', 'Pending')
                    ),
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_treatment_patient_id     ON treatment_events (patient_id);
CREATE INDEX IF NOT EXISTS idx_treatment_provider_id    ON treatment_events (provider_id);
CREATE INDEX IF NOT EXISTS idx_treatment_administered_at ON treatment_events (administered_at DESC);
CREATE INDEX IF NOT EXISTS idx_treatment_event_type     ON treatment_events (event_type);
CREATE INDEX IF NOT EXISTS idx_treatment_patient_time   ON treatment_events (patient_id, administered_at DESC);
