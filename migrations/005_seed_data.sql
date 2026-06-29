-- Migration 005: Seed realistic sample data
-- Depends on: all previous migrations

-- ─────────────────────────────────────────
-- PATIENTS (using provider IDs inserted in 001)
-- ─────────────────────────────────────────
INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Arjun Verma',       34, 'Male',   'O+',  1, '2024-01-10', '2024-01-18'
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Arjun Verma' AND admission_date = '2024-01-10');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Sneha Pillai',      28, 'Female', 'A+',  2, '2024-02-05', '2024-02-12'
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Sneha Pillai' AND admission_date = '2024-02-05');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Mohammed Al-Rashid',52, 'Male',   'B+',  1, '2024-03-01', NULL
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Mohammed Al-Rashid' AND admission_date = '2024-03-01');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Lakshmi Devi',      67, 'Female', 'AB+', 3, '2024-03-15', '2024-03-22'
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Lakshmi Devi' AND admission_date = '2024-03-15');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Rajesh Gupta',      45, 'Male',   'A-',  4, '2024-04-02', '2024-04-10'
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Rajesh Gupta' AND admission_date = '2024-04-02');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Fatima Khan',       31, 'Female', 'O-',  5, '2024-04-20', NULL
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Fatima Khan' AND admission_date = '2024-04-20');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Vikram Singh',      58, 'Male',   'B-',  2, '2024-05-08', '2024-05-15'
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Vikram Singh' AND admission_date = '2024-05-08');

INSERT INTO patients (name, age, gender, blood_group, provider_id, admission_date, discharge_date)
SELECT 'Pooja Joshi',       22, 'Female', 'AB-', 3, '2024-05-20', '2024-05-23'
WHERE NOT EXISTS (SELECT 1 FROM patients WHERE name = 'Pooja Joshi' AND admission_date = '2024-05-20');

-- ─────────────────────────────────────────
-- VITALS (for first 4 patients)
-- ─────────────────────────────────────────
DO $$
DECLARE
    p1 INTEGER; p2 INTEGER; p3 INTEGER; p4 INTEGER;
BEGIN
    SELECT id INTO p1 FROM patients WHERE name = 'Arjun Verma'       AND admission_date = '2024-01-10';
    SELECT id INTO p2 FROM patients WHERE name = 'Sneha Pillai'      AND admission_date = '2024-02-05';
    SELECT id INTO p3 FROM patients WHERE name = 'Mohammed Al-Rashid' AND admission_date = '2024-03-01';
    SELECT id INTO p4 FROM patients WHERE name = 'Lakshmi Devi'      AND admission_date = '2024-03-15';

    -- Patient 1 vitals
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p1 AND recorded_at = '2024-01-10 08:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p1, '2024-01-10 08:00:00+00', 78, 122, 80, 37.1, 98, 16);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p1 AND recorded_at = '2024-01-11 08:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p1, '2024-01-11 08:00:00+00', 82, 128, 84, 37.4, 97, 17);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p1 AND recorded_at = '2024-01-12 08:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p1, '2024-01-12 08:00:00+00', 76, 118, 76, 37.0, 99, 15);
    END IF;

    -- Patient 2 vitals
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p2 AND recorded_at = '2024-02-05 09:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p2, '2024-02-05 09:00:00+00', 92, 138, 90, 38.2, 95, 20);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p2 AND recorded_at = '2024-02-06 09:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p2, '2024-02-06 09:00:00+00', 88, 132, 86, 38.0, 96, 19);
    END IF;

    -- Patient 3 vitals (critical patient — still admitted)
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p3 AND recorded_at = '2024-03-01 06:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p3, '2024-03-01 06:00:00+00', 110, 160, 100, 38.9, 91, 24);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p3 AND recorded_at = '2024-03-02 06:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p3, '2024-03-02 06:00:00+00', 105, 154, 96, 38.5, 93, 22);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p3 AND recorded_at = '2024-03-03 06:00:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p3, '2024-03-03 06:00:00+00', 98, 148, 92, 38.1, 94, 21);
    END IF;

    -- Patient 4 vitals
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p4 AND recorded_at = '2024-03-15 07:30:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p4, '2024-03-15 07:30:00+00', 68, 145, 92, 36.8, 97, 14);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM vitals WHERE patient_id = p4 AND recorded_at = '2024-03-16 07:30:00+00') THEN
        INSERT INTO vitals (patient_id, recorded_at, heart_rate, blood_pressure_systolic, blood_pressure_diastolic, temperature_celsius, spo2_percent, respiratory_rate)
        VALUES (p4, '2024-03-16 07:30:00+00', 72, 140, 88, 36.9, 98, 15);
    END IF;
END $$;

-- ─────────────────────────────────────────
-- TREATMENT EVENTS
-- ─────────────────────────────────────────
DO $$
DECLARE
    p1 INTEGER; p2 INTEGER; p3 INTEGER; p4 INTEGER;
    pr1 INTEGER; pr2 INTEGER; pr3 INTEGER; pr4 INTEGER; pr5 INTEGER;
BEGIN
    SELECT id INTO p1 FROM patients WHERE name = 'Arjun Verma'        AND admission_date = '2024-01-10';
    SELECT id INTO p2 FROM patients WHERE name = 'Sneha Pillai'       AND admission_date = '2024-02-05';
    SELECT id INTO p3 FROM patients WHERE name = 'Mohammed Al-Rashid' AND admission_date = '2024-03-01';
    SELECT id INTO p4 FROM patients WHERE name = 'Lakshmi Devi'       AND admission_date = '2024-03-15';
    SELECT id INTO pr1 FROM providers WHERE name = 'Dr. Ananya Sharma';
    SELECT id INTO pr2 FROM providers WHERE name = 'Dr. Rajan Mehta';
    SELECT id INTO pr3 FROM providers WHERE name = 'Dr. Priya Nair';
    SELECT id INTO pr4 FROM providers WHERE name = 'Dr. Suresh Iyer';
    SELECT id INTO pr5 FROM providers WHERE name = 'Dr. Kavitha Reddy';

    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p1 AND administered_at = '2024-01-10 09:00:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p1, pr1, 'Diagnosis',  'Acute myocardial infarction — STEMI confirmed via ECG and troponin levels.', NULL, NULL, '2024-01-10 09:00:00+00', 'Stable');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p1 AND administered_at = '2024-01-10 10:30:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p1, pr1, 'Medication', 'Antiplatelet therapy initiated post STEMI diagnosis.', 'Aspirin', '325mg oral stat then 75mg daily', '2024-01-10 10:30:00+00', 'Improved');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p1 AND administered_at = '2024-01-18 11:00:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p1, pr1, 'Discharge',  'Patient discharged in stable condition. Follow-up in 2 weeks.', NULL, NULL, '2024-01-18 11:00:00+00', 'Discharged');
    END IF;

    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p2 AND administered_at = '2024-02-05 10:00:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p2, pr2, 'Diagnosis',  'Migraine with aura — moderate severity, photophobia and phonophobia present.', NULL, NULL, '2024-02-05 10:00:00+00', 'Stable');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p2 AND administered_at = '2024-02-05 11:00:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p2, pr2, 'Medication', 'Triptans prescribed for acute migraine attack.', 'Sumatriptan', '50mg oral PRN', '2024-02-05 11:00:00+00', 'Improved');
    END IF;

    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p3 AND administered_at = '2024-03-01 07:00:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p3, pr1, 'Emergency',  'Hypertensive crisis. BP 190/120 on admission. IV antihypertensive initiated.', 'Labetalol', '20mg IV bolus', '2024-03-01 07:00:00+00', 'Critical');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p3 AND administered_at = '2024-03-02 08:00:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p3, pr4, 'Procedure',  'Chest X-ray and echocardiogram ordered to assess cardiac involvement.', NULL, NULL, '2024-03-02 08:00:00+00', 'Pending');
    END IF;

    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p4 AND administered_at = '2024-03-15 08:30:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p4, pr3, 'Diagnosis',  'Type 2 Diabetes Mellitus with hypertension. HbA1c 9.2%.', NULL, NULL, '2024-03-15 08:30:00+00', 'Stable');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM treatment_events WHERE patient_id = p4 AND administered_at = '2024-03-15 09:30:00+00') THEN
        INSERT INTO treatment_events (patient_id, provider_id, event_type, description, medication, dosage, administered_at, outcome)
        VALUES (p4, pr5, 'Medication', 'Metformin initiated for T2DM management alongside lifestyle counselling.', 'Metformin', '500mg oral twice daily', '2024-03-15 09:30:00+00', 'Improved');
    END IF;
END $$;
