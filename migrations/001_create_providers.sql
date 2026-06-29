-- Migration 001: Create providers table
-- Run idempotently with IF NOT EXISTS

CREATE TABLE IF NOT EXISTS providers (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(150)    NOT NULL,
    specialty   VARCHAR(100)    NOT NULL,
    hospital_affiliation VARCHAR(200) NOT NULL,
    created_at  TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

-- Index for lookup by name
CREATE INDEX IF NOT EXISTS idx_providers_name ON providers (name);

-- Seed a few initial providers so FK constraints in later migrations can work
INSERT INTO providers (name, specialty, hospital_affiliation)
SELECT 'Dr. Ananya Sharma',   'Cardiology',          'Apollo Hospitals Delhi'
WHERE NOT EXISTS (SELECT 1 FROM providers WHERE name = 'Dr. Ananya Sharma');

INSERT INTO providers (name, specialty, hospital_affiliation)
SELECT 'Dr. Rajan Mehta',     'Neurology',           'Fortis Healthcare Mumbai'
WHERE NOT EXISTS (SELECT 1 FROM providers WHERE name = 'Dr. Rajan Mehta');

INSERT INTO providers (name, specialty, hospital_affiliation)
SELECT 'Dr. Priya Nair',      'General Medicine',    'AIIMS New Delhi'
WHERE NOT EXISTS (SELECT 1 FROM providers WHERE name = 'Dr. Priya Nair');

INSERT INTO providers (name, specialty, hospital_affiliation)
SELECT 'Dr. Suresh Iyer',     'Pulmonology',         'Manipal Hospital Bangalore'
WHERE NOT EXISTS (SELECT 1 FROM providers WHERE name = 'Dr. Suresh Iyer');

INSERT INTO providers (name, specialty, hospital_affiliation)
SELECT 'Dr. Kavitha Reddy',   'Endocrinology',       'Narayana Health Hyderabad'
WHERE NOT EXISTS (SELECT 1 FROM providers WHERE name = 'Dr. Kavitha Reddy');
