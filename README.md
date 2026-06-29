<div align="center">

<!-- Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=200&section=header&text=MedTrack&fontSize=72&fontColor=ffffff&fontAlignY=38&desc=Clinical%20Data%20Infrastructure%20Platform&descAlignY=60&descSize=22&animation=fadeIn" width="100%"/>

<!-- Badges Row 1 -->
<p>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/PostgreSQL-15-4169E1?style=for-the-badge&logo=postgresql&logoColor=white"/>
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white"/>
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white"/>
</p>

<!-- Badges Row 2 -->
<p>
  <img src="https://img.shields.io/badge/Status-Production%20Ready-00C851?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/SQL-Raw%20Parameterized-FF6B35?style=for-the-badge&logo=postgresql"/>
  <img src="https://img.shields.io/badge/Schema-3NF%20Normalized-6C63FF?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Endpoints-15%2B-FF4757?style=for-the-badge"/>
</p>

<br/>

> **A production-grade Clinical Data Infrastructure backend** — engineered for healthcare providers to capture, validate, normalize, and query patient vitals, treatment histories, and provider associations at scale. Built entirely on raw parameterized SQL with zero ORM abstraction.

<br/>

[**Live Docs →**](http://localhost:8000/docs) &nbsp;·&nbsp; [**ReDoc →**](http://localhost:8000/redoc) &nbsp;·&nbsp; [**Health Check →**](http://localhost:8000/health) &nbsp;·&nbsp; [**Report Bug**](https://github.com/YOUR_USERNAME/MedTrack/issues)

</div>

---

## 📋 Table of Contents

- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Key Advantages](#-key-advantages)
- [System Architecture](#-system-architecture)
- [Data Flow](#-data-flow)
- [ETL Pipeline Deep Dive](#-etl-pipeline-deep-dive)
- [Database Design](#-database-design)
- [API Reference](#-api-reference)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Running the ETL](#-running-the-etl)
- [Sample curl Commands](#-sample-curl-commands)
- [Performance & Design Decisions](#-performance--design-decisions)
- [Security Considerations](#-security-considerations)
- [Future Roadmap](#-future-roadmap)

---

## 🔴 The Problem

Modern healthcare systems generate an enormous volume of clinical data — patient vitals recorded every few hours, treatment events across multiple providers, medications administered across departments. This data is:

```
╔══════════════════════════════════════════════════════════════════════════╗
║                     REAL-WORLD CLINICAL DATA CHALLENGES                 ║
╠══════════════════════════════════════════════════════════════════════════╣
║  ① FRAGMENTATION    │ Patient data siloed across multiple systems        ║
║                     │ No single source of truth for a patient record     ║
╠══════════════════════════════════════════════════════════════════════════╣
║  ② DATA QUALITY     │ Raw vitals arrive in inconsistent formats          ║
║                     │ Mixed date formats, free-text BP strings,          ║
║                     │ out-of-range entries, missing critical fields       ║
╠══════════════════════════════════════════════════════════════════════════╣
║  ③ QUERY COMPLEXITY │ Time-series vitals need fast range queries          ║
║                     │ Aggregations (avg/min/max) across thousands of rows ║
║                     │ Cross-entity JOINs (patient ↔ provider ↔ events)   ║
╠══════════════════════════════════════════════════════════════════════════╣
║  ④ SECURITY         │ Medical data is a top target for SQL injection      ║
║                     │ Unparameterized queries expose PHI (HIPAA risk)     ║
╠══════════════════════════════════════════════════════════════════════════╣
║  ⑤ REPRODUCIBILITY  │ "Works on my machine" is unacceptable in clinical  ║
║                     │ environments — deployments must be deterministic    ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## 🟢 The Solution

MedTrack addresses every one of these challenges with a layered, purpose-built backend infrastructure:

```
PROBLEM                         MEDTRACK SOLUTION
──────────────────────────────────────────────────────────────────────────

① Fragmented data          →   Fully normalized 3NF PostgreSQL schema
                                Entities linked by foreign keys with
                                ON DELETE CASCADE referential integrity

② Poor data quality        →   3-stage ETL pipeline:
                                validate → normalize → ingest
                                Rejects bad rows, logs reasons, standardizes
                                all formats before a single DB write occurs

③ Slow / complex queries   →   Composite indexes on (patient_id, recorded_at)
                                Pre-built aggregate endpoint (avg/min/max)
                                Time-series range queries using TIMESTAMPTZ

④ SQL injection risk       →   100% parameterized queries via psycopg2 %s
                                Zero f-string interpolation in any SQL
                                Pydantic v2 validates all incoming payloads

⑤ Deployment reliability   →   Docker Compose with service health checks
                                Migrations run in order, idempotently
                                Volumes persist data across restarts
```

---

## ⚡ Key Advantages

<table>
<tr>
<td width="50%">

### 🔒 Security-First SQL
Every single database query uses `%s` parameterized binding via `psycopg2`. No f-strings, no string concatenation, no ORMs hiding unsafe patterns. SQL injection is **architecturally impossible**.

</td>
<td width="50%">

### 🏗️ Pure Relational Design
Third Normal Form (3NF) schema — no redundant columns, no update anomalies. Every fact lives in exactly one place. Provider changes propagate via FK cascade.

</td>
</tr>
<tr>
<td width="50%">

### 📊 ETL with Clinical Intelligence
Validation rejects vitals outside physiologically possible ranges before they ever touch the database. Rejection reasons are logged with row index and field-level detail.

</td>
<td width="50%">

### ⚡ Connection Pool Architecture
`ThreadedConnectionPool` (min=2, max=10) ensures FastAPI threads never wait for cold connections. Context manager guarantees pool release even on exceptions.

</td>
</tr>
<tr>
<td width="50%">

### 🔄 Idempotent Operations
Migration files use `IF NOT EXISTS` on every DDL statement. Seed data uses existence checks before `INSERT`. You can re-run migrations safely in any environment.

</td>
<td width="50%">

### 📦 Reproducible Deployments
Docker Compose pins `postgres:15`, binds migrations and app source as volumes, and uses a `service_healthy` condition ensuring the DB is ready before the API starts.

</td>
</tr>
</table>

---

## 🏛️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          MEDTRACK PLATFORM                                  │
│                                                                             │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                     DOCKER COMPOSE NETWORK                          │   │
│  │                                                                      │   │
│  │   ┌────────────────────────────┐     ┌──────────────────────────┐   │   │
│  │   │   medtrack_app (port 8000) │     │  medtrack_db (port 5432) │   │   │
│  │   │                            │     │                          │   │   │
│  │   │  ┌──────────────────────┐  │     │  ┌────────────────────┐  │   │   │
│  │   │  │      FastAPI         │  │     │  │   PostgreSQL 15     │  │   │   │
│  │   │  │   + Uvicorn          │  │     │  │                    │  │   │   │
│  │   │  └──────────┬───────────┘  │     │  │  ┌──────────────┐  │  │   │   │
│  │   │             │              │     │  │  │  providers   │  │  │   │   │
│  │   │  ┌──────────▼───────────┐  │     │  │  ├──────────────┤  │  │   │   │
│  │   │  │   Router Layer       │  │     │  │  │  patients    │  │  │   │   │
│  │   │  │  /patients           │  │     │  │  ├──────────────┤  │  │   │   │
│  │   │  │  /vitals             │  │     │  │  │  vitals      │  │  │   │   │
│  │   │  │  /treatments         │◄─┼─────┼─►│  ├──────────────┤  │  │   │   │
│  │   │  │  /providers          │  │ SQL │  │  │  treatment_  │  │  │   │   │
│  │   │  │  /health             │  │     │  │  │  events      │  │  │   │   │
│  │   │  └──────────┬───────────┘  │     │  │  └──────────────┘  │  │   │   │
│  │   │             │              │     │  └────────────────────┘  │   │   │
│  │   │  ┌──────────▼───────────┐  │     │                          │   │   │
│  │   │  │  Connection Pool     │  │     │  Volume: pgdata (persist) │   │   │
│  │   │  │  ThreadedPool(2–10)  │  │     │  Healthcheck: pg_isready  │   │   │
│  │   │  └──────────────────────┘  │     └──────────────────────────┘   │   │
│  │   │                            │                                      │   │
│  │   │  ┌──────────────────────┐  │                                      │   │
│  │   │  │   ETL Pipeline       │  │     volumes/: app/, data/,           │   │
│  │   │  │  validate → normalize│  │     migrations/, scripts/            │   │
│  │   │  │  → ingest (batch)    │  │     mounted for live reload          │   │
│  │   │  └──────────────────────┘  │                                      │   │
│  │   └────────────────────────────┘                                      │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
           ▲                                        ▲
           │  HTTP / JSON                           │  psql / migrations
    ┌──────┴──────┐                        ┌────────┴────────┐
    │   Clients   │                        │  Admin / DevOps │
    │ curl/Postman│                        │  run_migrations  │
    │ Browser/App │                        │  run_etl        │
    └─────────────┘                        └─────────────────┘
```

---

## 🔄 Data Flow

### Request → Response Flow (API)

```
  CLIENT REQUEST
       │
       ▼
  ┌─────────────────────────────────────────────────────────┐
  │  FastAPI (Uvicorn ASGI)                                 │
  │                                                         │
  │  ① Pydantic v2 Request Validation                       │
  │     • Type coercion                                     │
  │     • Field constraints (ge/le/min_length)              │
  │     • Cross-field validators (@model_validator)         │
  │     • Returns HTTP 422 on failure with field details    │
  │                                                         │
  │  ② Router dispatches to handler function                │
  │                                                         │
  │  ③ get_db_cursor() — acquires conn from pool            │
  │     ┌─────────────────────────────────────────────┐    │
  │     │  psycopg2 ThreadedConnectionPool             │    │
  │     │  pool.getconn() → execute() → pool.putconn() │    │
  │     │  Rollback on exception, commit if commit=True │    │
  │     └─────────────────────────────────────────────┘    │
  │                                                         │
  │  ④ Parameterized SQL executes against PostgreSQL        │
  │     cur.execute("SELECT ... WHERE id = %s", (id,))      │
  │                                                         │
  │  ⑤ Row data mapped → Pydantic Response model           │
  │     • HTTP 404 if entity not found                      │
  │     • HTTP 201 for successful creation                  │
  │     • HTTP 200 for reads / aggregates                   │
  │                                                         │
  └─────────────────────────────────────────────────────────┘
       │
       ▼
  JSON RESPONSE
```

### ETL Data Flow (CSV → PostgreSQL)

```
  data/sample_raw_data.csv
           │
           │  pd.read_csv(dtype=str)  — all fields read as strings
           ▼
  ┌─────────────────────────────────────────────────────────────┐
  │  STAGE 1 — validate.py                                      │
  │                                                             │
  │  For every row, check:                                      │
  │                                                             │
  │  ┌──────────────┐    ┌────────────────┐    ┌─────────────┐ │
  │  │ patient_id   │    │  recorded_at   │    │ vital signs │ │
  │  │ present?     │    │  present &     │    │ within      │ │
  │  │ numeric?     │    │  parseable?    │    │ clinical    │ │
  │  └──────┬───────┘    └───────┬────────┘    │ ranges?     │ │
  │         │                   │              └──────┬──────┘ │
  │         └──────────────┬────┘                    │        │
  │                        ▼                         │        │
  │              ┌──────────────────┐                │        │
  │              │  Any failure?    │◄───────────────┘        │
  │              └────────┬─────────┘                         │
  │                ┌──────┴──────┐                            │
  │                │             │                            │
  │               YES            NO                           │
  │                │             │                            │
  │                ▼             ▼                            │
  │        rejected_df     accepted_df                        │
  │        logged to       passes to                          │
  │        rejected_       Stage 2                            │
  │        rows.log                                           │
  └─────────────────────────────────────────────────────────--┘
           │
           │  accepted_df
           ▼
  ┌─────────────────────────────────────────────────────────────┐
  │  STAGE 2 — normalize.py                                     │
  │                                                             │
  │  recorded_at  ──► Try 10 date formats → ISO 8601           │
  │                   "10/01/2024 10:30"   → "2024-01-10 10:30:00"
  │                   "01-12-2024 08:00"   → "2024-12-01 08:00:00"
  │                   "2024-02-06 09:00"   → unchanged          │
  │                                                             │
  │  patient_name ──► .strip().title()                          │
  │                   "ARJUN VERMA" → "Arjun Verma"             │
  │                   "arjun verma" → "Arjun Verma"             │
  │                                                             │
  │  blood_pressure ► regex split on "/"                        │
  │                   "128/84" → systolic=128, diastolic=84     │
  │                                                             │
  │  missing fields ► sensible defaults                         │
  │                   temperature → 37.0°C                      │
  │                   respiratory_rate → 16 /min                │
  │                                                             │
  │  all vitals   ──► cast to correct numeric types             │
  └─────────────────────────────────────────────────────────────┘
           │
           │  normalized_df
           ▼
  ┌─────────────────────────────────────────────────────────────┐
  │  STAGE 3 — ingest.py                                        │
  │                                                             │
  │  ① Deduplicate on (patient_id, recorded_at)                 │
  │                                                             │
  │  ② Build list of tuples for executemany                     │
  │     [(pid, ts, hr, bps, bpd, temp, spo2, rr), ...]         │
  │                                                             │
  │  ③ cur.executemany(INSERT_SQL, records)                     │
  │     INSERT INTO vitals (...) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
  │     ON CONFLICT DO NOTHING  ← idempotent re-runs           │
  │                                                             │
  │  ④ conn.commit()  ← single atomic transaction               │
  │                                                             │
  │  ✓ Ingested X records into vitals table                     │
  └─────────────────────────────────────────────────────────────┘
           │
           ▼
   PostgreSQL vitals table
```

---

## 🗄️ Database Design

### Entity-Relationship Diagram

```
┌────────────────────────────────┐
│           providers            │
├────────────────────────────────┤
│ PK  id             SERIAL      │
│     name           VARCHAR(150)│
│     specialty      VARCHAR(100)│
│     hospital_aff.. VARCHAR(200)│
│     created_at     TIMESTAMPTZ │
└───────────┬────────────────────┘
            │ 1
            │ has many
            │ N
            ├──────────────────────────────────────────────────┐
            │                                                  │
┌───────────▼────────────────────┐              ┌─────────────▼───────────────────┐
│           patients             │              │         treatment_events         │
├────────────────────────────────┤              ├─────────────────────────────────┤
│ PK  id             SERIAL      │              │ PK  id             SERIAL        │
│     name           VARCHAR(150)│    ┌────────►│     patient_id     FK→patients   │
│     age            SMALLINT    │    │         │     provider_id    FK→providers  │
│     gender         VARCHAR(20) │    │         │     event_type     VARCHAR(100)  │
│     blood_group    VARCHAR(5)  │    │         │     description    TEXT          │
│ FK  provider_id ──►providers  │    │         │     medication     VARCHAR(200)  │
│     admission_date DATE        │    │         │     dosage         VARCHAR(100)  │
│     discharge_date DATE        │    │         │     administered_at TIMESTAMPTZ  │
│     created_at     TIMESTAMPTZ │    │         │     outcome        VARCHAR(50)   │
└───────────┬────────────────────┘    │         │     created_at     TIMESTAMPTZ   │
            │ 1                       │         └─────────────────────────────────┘
            │ has many                │
            │ N                       │
┌───────────▼────────────────────┐   │
│            vitals              │   │
├────────────────────────────────┤   │
│ PK  id             SERIAL      ├───┘
│ FK  patient_id ──► patients    │
│     recorded_at    TIMESTAMPTZ │
│     heart_rate     SMALLINT    │  CHECK: 20 ≤ x ≤ 300
│     bp_systolic    SMALLINT    │  CHECK: 50 ≤ x ≤ 300
│     bp_diastolic   SMALLINT    │  CHECK: 20 ≤ x ≤ 200
│     temperature_c  NUMERIC(4,1)│  CHECK: 30.0 ≤ x ≤ 45.0
│     spo2_percent   SMALLINT    │  CHECK: 0 ≤ x ≤ 100
│     respiratory_r  SMALLINT    │  CHECK: 5 ≤ x ≤ 60
└────────────────────────────────┘
```

### Database Constraints Matrix

```
┌────────────────────┬─────────────┬───────────────┬────────────────────────────┐
│  Table             │  Column     │  Constraint   │  Rule                      │
├────────────────────┼─────────────┼───────────────┼────────────────────────────┤
│  patients          │  age        │  CHECK        │  0 ≤ age ≤ 150             │
│  patients          │  gender     │  CHECK        │  IN ('Male','Female','Other')│
│  patients          │  blood_group│  CHECK        │  IN (8 ABO/Rh types)       │
│  patients          │  provider_id│  FK + CASCADE │  Must exist in providers   │
│  patients          │  dates      │  CHECK        │  discharge ≥ admission      │
├────────────────────┼─────────────┼───────────────┼────────────────────────────┤
│  vitals            │  heart_rate │  CHECK        │  20 – 300 bpm              │
│  vitals            │  bp_systolic│  CHECK        │  50 – 300 mmHg             │
│  vitals            │  bp_diastol │  CHECK        │  20 – 200 mmHg             │
│  vitals            │  bp pair    │  CHECK        │  systolic > diastolic       │
│  vitals            │  temperature│  CHECK        │  30.0 – 45.0 °C            │
│  vitals            │  spo2       │  CHECK        │  0 – 100 %                 │
│  vitals            │  resp_rate  │  CHECK        │  5 – 60 /min               │
│  vitals            │  patient_id │  FK + CASCADE │  Must exist in patients    │
├────────────────────┼─────────────┼───────────────┼────────────────────────────┤
│  treatment_events  │  event_type │  CHECK        │  IN (9 defined types)      │
│  treatment_events  │  outcome    │  CHECK        │  IN (7 defined outcomes)   │
│  treatment_events  │  patient_id │  FK + CASCADE │  Must exist in patients    │
│  treatment_events  │  provider_id│  FK + CASCADE │  Must exist in providers   │
└────────────────────┴─────────────┴───────────────┴────────────────────────────┘
```

### Index Strategy

```
Table               Index Name                    Columns                  Purpose
───────────────────────────────────────────────────────────────────────────────────
providers           idx_providers_name            (name)                   Name lookup
patients            idx_patients_provider_id      (provider_id)            FK join
patients            idx_patients_admission_date   (admission_date)         Date range
patients            idx_patients_name             (name)                   Search
vitals              idx_vitals_patient_id         (patient_id)             FK join
vitals              idx_vitals_recorded_at        (recorded_at DESC)       Time-series
vitals              idx_vitals_patient_time       (patient_id, rec DESC)   ← COMPOSITE
                                                                           Covers both
                                                                           filter + sort
treatment_events    idx_treatment_patient_id      (patient_id)             FK join
treatment_events    idx_treatment_provider_id     (provider_id)            FK join
treatment_events    idx_treatment_administered_at (administered_at DESC)   Date range
treatment_events    idx_treatment_event_type      (event_type)             GROUP BY
treatment_events    idx_treatment_patient_time    (patient_id, adm DESC)   ← COMPOSITE
```

> The composite index `(patient_id, recorded_at DESC)` on `vitals` is the most critical performance index — it eliminates full table scans for the most common query pattern: *"give me this patient's vitals in reverse-chronological order."*

---

## 📡 API Reference

### Endpoint Map

```
  MedTrack REST API  — Base URL: http://localhost:8000
  ─────────────────────────────────────────────────────────────────

  /health ──────────────────────────────────────── GET
  │
  ├─── /patients ────────────────────────────────── GET   (list + JOIN)
  │    ├─── /patients ────────────────────────────── POST  (create)
  │    ├─── /patients/{id} ────────────────────────── GET   (detail)
  │    ├─── /patients/{id}/vitals ─────────────────── GET   (all vitals)
  │    ├─── /patients/{id}/vitals/latest ──────────── GET   (newest row)
  │    └─── /patients/{id}/treatments ─────────────── GET   (all events)
  │
  ├─── /vitals ──────────────────────────────────── POST  (record)
  │    ├─── /vitals/range?patient_id=&from=&to= ───── GET   (time-series)
  │    └─── /vitals/aggregate?patient_id= ─────────── GET   (avg/min/max)
  │
  ├─── /treatments ──────────────────────────────── POST  (log event)
  │    └─── /treatments/summary?from=&to= ─────────── GET   (count by type)
  │
  └─── /providers ───────────────────────────────── GET   (list + patient_count)
       ├─── /providers ─────────────────────────────── POST  (create)
       ├─── /providers/{id} ───────────────────────── GET   (detail)
       └─── /providers/{id}/patients ─────────────── GET   (patients list)
```

### Detailed Endpoint Reference

#### 🏥 System

| Method | Endpoint | Description | Success | Error |
|--------|----------|-------------|---------|-------|
| `GET` | `/health` | DB connectivity check | `200 {"status":"ok","db":"connected"}` | `503` if DB unreachable |

#### 👤 Patients

| Method | Endpoint | SQL Pattern | Success | Error |
|--------|----------|-------------|---------|-------|
| `GET` | `/patients` | `SELECT ... FROM patients INNER JOIN providers` | `200 [PatientResponse]` | — |
| `GET` | `/patients/{id}` | `SELECT ... WHERE p.id = %s` | `200 PatientResponse` | `404` if not found |
| `POST` | `/patients` | `INSERT INTO patients ... RETURNING id` | `201 {id, message}` | `404` if provider missing, `422` validation |
| `GET` | `/patients/{id}/vitals` | `SELECT ... WHERE patient_id = %s ORDER BY recorded_at DESC` | `200 [VitalsResponse]` | `404` if patient missing |
| `GET` | `/patients/{id}/vitals/latest` | `... ORDER BY recorded_at DESC LIMIT 1` | `200 VitalsResponse` | `404` if patient or no vitals |
| `GET` | `/patients/{id}/treatments` | `SELECT ... WHERE patient_id = %s ORDER BY administered_at DESC` | `200 [TreatmentEventResponse]` | `404` if patient missing |

#### 📊 Vitals

| Method | Endpoint | Query Params | SQL Pattern | Success |
|--------|----------|-------------|-------------|---------|
| `POST` | `/vitals` | — | `INSERT INTO vitals ... RETURNING id` | `201` |
| `GET` | `/vitals/range` | `patient_id`, `from`, `to` | `WHERE patient_id=%s AND recorded_at BETWEEN %s AND %s` | `200 [VitalsResponse]` |
| `GET` | `/vitals/aggregate` | `patient_id` | `SELECT AVG(), MIN(), MAX() ... GROUP BY patient_id` | `200 VitalsAggregate` |

#### 💊 Treatments

| Method | Endpoint | Query Params | Description | Success |
|--------|----------|-------------|-------------|---------|
| `POST` | `/treatments` | — | Log treatment event with FK validation | `201` |
| `GET` | `/treatments/summary` | `from`, `to` | `GROUP BY event_type, COUNT(*)` in date range | `200 [TreatmentSummaryItem]` |

#### 🏨 Providers

| Method | Endpoint | SQL Pattern | Success |
|--------|----------|-------------|---------|
| `GET` | `/providers` | `LEFT JOIN patients GROUP BY provider.id, COUNT(patient.id)` | `200 [ProviderWithPatientCount]` |
| `GET` | `/providers/{id}` | `SELECT ... WHERE id = %s` | `200 ProviderResponse` |
| `POST` | `/providers` | `INSERT INTO providers ... RETURNING id` | `201` |
| `GET` | `/providers/{id}/patients` | `SELECT ... WHERE provider_id = %s` | `200 [PatientResponse]` |

---

## 🛠️ Tech Stack

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        TECHNOLOGY DECISIONS                             │
├────────────────────┬──────────────────┬──────────────────────────────────┤
│  Layer             │  Technology      │  Why This Choice                 │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  Language          │  Python 3.11     │  Latest stable; match-case,      │
│                    │                  │  tomllib, faster CPython          │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  API Framework     │  FastAPI 0.111   │  Auto OpenAPI docs, Pydantic v2  │
│                    │                  │  native, async-ready, fast        │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  Database          │  PostgreSQL 15   │  TIMESTAMPTZ native, JSONB,      │
│                    │                  │  advanced CHECK constraints,      │
│                    │                  │  composite indexes, ACID          │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  DB Driver         │  psycopg2 2.9.9  │  Mature, thread-safe, connection │
│                    │                  │  pool built-in, %s parameterized  │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  Validation        │  Pydantic v2     │  Rust-backed, 5–50x faster than  │
│                    │                  │  v1, strict mode, model_validator │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  ETL Processing    │  pandas 2.2      │  Vectorized ops, multi-format    │
│                    │                  │  date parsing, robust NA handling │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  Containerization  │  Docker Compose  │  Deterministic environments,     │
│                    │  v3.9            │  service_healthy condition,       │
│                    │                  │  named volumes for persistence    │
├────────────────────┼──────────────────┼──────────────────────────────────┤
│  SQL Approach      │  Raw parameterized│  Explicit, auditable, portable,  │
│                    │  (no ORM)        │  zero magic, full SQL feature set │
└────────────────────┴──────────────────┴──────────────────────────────────┘
```

**Why No ORM?**

> ORMs hide the SQL. In a clinical data system where query correctness is non-negotiable, every SQL statement should be readable, reviewable, and auditable by a DBA or regulator without understanding Python abstractions. Raw parameterized SQL also enables full use of PostgreSQL-specific features (TIMESTAMPTZ, composite indexes, RETURNING, ON CONFLICT) without fighting an ORM's abstraction layer.

---

## 📁 Project Structure

```
MedTrack/
│
├── 📄 docker-compose.yml          # Service orchestration (app + db)
├── 📄 Dockerfile                  # Python 3.11-slim + libpq-dev
├── 📄 requirements.txt            # All versions pinned
├── 📄 README.md                   # This file
│
├── 📂 migrations/                 # Versioned schema files (plain SQL)
│   ├── 001_create_providers.sql   # providers table + seed 5 providers
│   ├── 002_create_patients.sql    # patients table + FK + CHECK constraints
│   ├── 003_create_vitals.sql      # vitals table + clinical CHECK + indexes
│   ├── 004_create_treatment_events.sql  # events table + dual FK + enum CHECKs
│   └── 005_seed_data.sql          # 8 patients, 11 vitals, 9 treatment events
│
├── 📂 app/
│   ├── 📄 __init__.py
│   ├── 📄 main.py                 # FastAPI app + lifespan + /health + CORS
│   ├── 📄 database.py             # ThreadedConnectionPool + get_db_cursor()
│   │
│   ├── 📂 models/
│   │   ├── 📄 __init__.py
│   │   └── 📄 schemas.py          # Pydantic v2 — all request/response models
│   │
│   ├── 📂 routers/
│   │   ├── 📄 __init__.py
│   │   ├── 📄 patients.py         # 6 endpoints (CRUD + sub-resources)
│   │   ├── 📄 vitals.py           # 3 endpoints (POST, range, aggregate)
│   │   ├── 📄 treatments.py       # 2 endpoints (POST, summary)
│   │   └── 📄 providers.py        # 4 endpoints (list+count, get, create, patients)
│   │
│   └── 📂 etl/
│       ├── 📄 __init__.py
│       ├── 📄 validate.py         # Clinical range validation + rejection log
│       ├── 📄 normalize.py        # Date parsing, BP splitting, title-casing
│       └── 📄 ingest.py           # Orchestrator → batch executemany INSERT
│
├── 📂 data/
│   ├── 📄 sample_raw_data.csv     # 38 rows: messy, duplicates, out-of-range
│   └── 📄 rejected_rows.log       # Generated at ETL runtime
│
└── 📂 scripts/
    ├── 📄 run_migrations.py       # Ordered SQL file runner (idempotent)
    └── 📄 run_etl.py              # ETL entry point with --csv flag
```

---

## 🚀 Getting Started

### Prerequisites

```bash
# Verify Docker is installed and running
docker --version          # Docker 24.0+
docker compose version    # Docker Compose v2.x

# Verify you are in the project root
ls docker-compose.yml     # should exist
```

### Step 1 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/MedTrack.git
cd MedTrack
```

### Step 2 — Start Containers

```bash
docker compose up --build -d
```

```
[+] Building 12.3s (10/10) FINISHED
 => [app] FROM python:3.11-slim
 => [app] RUN apt-get install libpq-dev gcc
 => [app] COPY requirements.txt .
 => [app] RUN pip install -r requirements.txt
 => [app] COPY . .
[+] Running 2/2
 ✔ Container medtrack_db   Healthy
 ✔ Container medtrack_app  Started
```

> The `app` container waits for the `db` container to pass its `pg_isready` health check before starting. No race conditions.

### Step 3 — Run Database Migrations

```bash
docker compose exec app python scripts/run_migrations.py
```

```
════════════════════════════════════════════════════
  MedTrack — Database Migration Runner
════════════════════════════════════════════════════

  Running: 001_create_providers.sql
  ✓ 001_create_providers.sql — applied successfully.

  Running: 002_create_patients.sql
  ✓ 002_create_patients.sql — applied successfully.

  Running: 003_create_vitals.sql
  ✓ 003_create_vitals.sql — applied successfully.

  Running: 004_create_treatment_events.sql
  ✓ 004_create_treatment_events.sql — applied successfully.

  Running: 005_seed_data.sql
  ✓ 005_seed_data.sql — applied successfully.

  ────────────────────────────────────────────────
  Migrations complete: 5 succeeded, 0 failed.
  ────────────────────────────────────────────────
```

### Step 4 — Explore the API

| Interface | URL |
|-----------|-----|
| 📖 Swagger UI (interactive) | http://localhost:8000/docs |
| 📘 ReDoc (reference) | http://localhost:8000/redoc |
| 💚 Health Check | http://localhost:8000/health |

---

## 🔁 Running the ETL

### Run with Default CSV

```bash
docker compose exec app python scripts/run_etl.py
```

### Run with Custom CSV

```bash
docker compose exec app python scripts/run_etl.py --csv /app/data/my_custom_file.csv
```

### Expected ETL Output

```
════════════════════════════════════════════════════════════
  MedTrack ETL Pipeline
════════════════════════════════════════════════════════════
  Source : /app/data/sample_raw_data.csv

  [1/3] Read 38 raw rows from CSV.

  ────────────────────────────────────────────────────────
    ETL VALIDATION SUMMARY
  ────────────────────────────────────────────────────────
    Total rows processed : 38
    Accepted             : 26
    Rejected             : 12
    Rejection log        : /app/data/rejected_rows.log
  ────────────────────────────────────────────────────────

  [2/3] Validation done — 26 accepted, 12 rejected.
  [3/3] Normalization done — 26 rows normalized.

  Removed 2 duplicate row(s) before insert.
  ✓ Ingested 24 records into vitals table.
════════════════════════════════════════════════════════════
```

### Rejection Log Sample (`data/rejected_rows.log`)

```
2024-01-01T10:00:00 | REJECTED | row=21 patient_id=1 recorded_at=10/01/2024 10:30 | Duplicate of row 0
2024-01-01T10:00:00 | REJECTED | row=23 patient_id=  recorded_at=2024-01-16 10:00  | Missing patient_id
2024-01-01T10:00:00 | REJECTED | row=27 patient_id=1 recorded_at=2024-01-14 10:00  | heart_rate=350 out of clinical range [20, 300]
2024-01-01T10:00:00 | REJECTED | row=28 patient_id=2 recorded_at=2024-02-08 09:00  | blood_pressure_systolic=280 out of clinical range [50, 300]; blood_pressure_diastolic=180 out of clinical range [20, 200]
2024-01-01T10:00:00 | REJECTED | row=29 patient_id=3 recorded_at=2024-03-05 06:00  | temperature_celsius=45.8 out of clinical range [30.0, 45.0]
2024-01-01T10:00:00 | REJECTED | row=30 patient_id=4 recorded_at=2024-03-18 07:30  | spo2_percent=110 out of clinical range [0, 100]
```

---

## 🧪 Sample curl Commands

### Health Check

```bash
curl -s http://localhost:8000/health | python -m json.tool
```
```json
{
    "status": "ok",
    "db": "connected"
}
```

---

### List All Patients (with Provider JOIN)

```bash
curl -s http://localhost:8000/patients | python -m json.tool
```
```json
[
  {
    "id": 1,
    "name": "Arjun Verma",
    "age": 34,
    "gender": "Male",
    "blood_group": "O+",
    "provider_id": 1,
    "provider_name": "Dr. Ananya Sharma",
    "admission_date": "2024-01-10",
    "discharge_date": "2024-01-18",
    "created_at": "2024-06-01T10:00:00+00:00"
  }
]
```

---

### Get Latest Vitals for Patient

```bash
curl -s http://localhost:8000/patients/3/vitals/latest | python -m json.tool
```
```json
{
    "id": 9,
    "patient_id": 3,
    "recorded_at": "2024-03-03T06:00:00+00:00",
    "heart_rate": 98,
    "blood_pressure_systolic": 148,
    "blood_pressure_diastolic": 92,
    "temperature_celsius": 38.1,
    "spo2_percent": 94,
    "respiratory_rate": 21
}
```

---

### Time-Series Vitals Query

```bash
curl -s "http://localhost:8000/vitals/range?patient_id=1&from=2024-01-01T00:00:00&to=2024-12-31T23:59:59" \
     | python -m json.tool
```

---

### Aggregate Statistics

```bash
curl -s "http://localhost:8000/vitals/aggregate?patient_id=3" | python -m json.tool
```
```json
{
    "patient_id": 3,
    "total_readings": 3,
    "avg_heart_rate": 104.33,
    "min_heart_rate": 98.0,
    "max_heart_rate": 110.0,
    "avg_blood_pressure_systolic": 154.0,
    "avg_spo2_percent": 92.67,
    "avg_temperature_celsius": 38.5
}
```

---

### Providers with Patient Count

```bash
curl -s http://localhost:8000/providers | python -m json.tool
```
```json
[
  {
    "id": 1,
    "name": "Dr. Ananya Sharma",
    "specialty": "Cardiology",
    "hospital_affiliation": "Apollo Hospitals Delhi",
    "patient_count": 2,
    "created_at": "2024-06-01T10:00:00+00:00"
  }
]
```

---

### Create a New Patient

```bash
curl -X POST http://localhost:8000/patients \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Rohit Sharma",
    "age": 38,
    "gender": "Male",
    "blood_group": "B+",
    "provider_id": 1,
    "admission_date": "2024-06-15"
  }' | python -m json.tool
```
```json
{
    "message": "Patient created successfully.",
    "id": 9
}
```

---

### Treatment Summary in Date Range

```bash
curl -s "http://localhost:8000/treatments/summary?from=2024-01-01T00:00:00&to=2024-12-31T23:59:59" \
     | python -m json.tool
```
```json
[
  {"event_type": "Medication", "total_count": 3},
  {"event_type": "Diagnosis",  "total_count": 3},
  {"event_type": "Discharge",  "total_count": 1},
  {"event_type": "Emergency",  "total_count": 1},
  {"event_type": "Procedure",  "total_count": 1}
]
```

---

## ⚙️ Performance & Design Decisions

### Connection Pool Sizing

```
ThreadedConnectionPool(minconn=2, maxconn=10)

Why min=2:
  Pre-warms 2 connections on startup — first requests never wait for
  TCP handshake + PostgreSQL authentication (saves ~30–100ms).

Why max=10:
  Balances memory (each PG connection ≈ 5–10 MB RAM) against concurrency.
  For 10 worker threads, 10 connections = 1:1 ratio = zero pool starvation.
  Tune POOL_MAX_CONN env var for production load.
```

### Why TIMESTAMPTZ vs TIMESTAMP?

```
vitals.recorded_at    → TIMESTAMPTZ (with timezone)
treatment_events.administered_at → TIMESTAMPTZ

A multi-hospital system has clinicians in different time zones.
TIMESTAMPTZ stores UTC internally + converts on read.
TIMESTAMP (without TZ) would silently store wall-clock time,
causing 5.5-hour errors for IST users, 8-hour errors for CST.
```

### The Composite Index Decision

```sql
-- This query pattern is the hottest path in the system:
SELECT * FROM vitals
WHERE patient_id = $1
ORDER BY recorded_at DESC;

-- Without composite index: PostgreSQL scans idx_vitals_patient_id,
-- then sorts the result → O(n log n) sort step.

-- With (patient_id, recorded_at DESC): index already sorted correctly.
-- PostgreSQL reads index pages in order → zero sort step → faster.
CREATE INDEX idx_vitals_patient_time ON vitals (patient_id, recorded_at DESC);
```

---

## 🔐 Security Considerations

### SQL Injection — Parameterized Queries

```python
# ✅ CORRECT — MedTrack always does this
cur.execute(
    "SELECT * FROM patients WHERE id = %s AND provider_id = %s",
    (patient_id, provider_id)
)

# ❌ NEVER — f-string interpolation (SQL injection vector)
cur.execute(f"SELECT * FROM patients WHERE id = {patient_id}")
```

> psycopg2 sends `%s` values as **separate protocol-level parameters** — the database driver handles escaping. The SQL string and data are **never concatenated at the Python level**.

### Input Validation Layers

```
Layer 1 — Pydantic v2 (API boundary)
  • Type coercion and validation before any handler code runs
  • HTTP 422 with field-level error details on failure
  • Enum validation for gender, blood_group, event_type, outcome

Layer 2 — Business Logic (handler code)
  • FK existence checks (does this patient/provider exist?)
  • Business rules (discharge_date ≥ admission_date)
  • HTTP 404 with descriptive message

Layer 3 — PostgreSQL CHECK Constraints (database boundary)
  • Last line of defense — rejects any invalid data that bypasses Layer 1+2
  • Cannot be circumvented by application bugs
```

### Data at Rest

For production deployment, add:

```bash
# Encrypt PostgreSQL volume
# Add to docker-compose.yml environment:
POSTGRES_HOST_AUTH_METHOD: scram-sha-256

# Enable SSL for DB connection:
DB_SSLMODE=require
```

---

## 🗺️ Future Roadmap

```
Phase 1 — Core Platform (✅ Complete)
├── ✅ Normalized 3NF PostgreSQL schema
├── ✅ 15+ parameterized SQL API endpoints
├── ✅ 3-stage ETL pipeline (validate → normalize → ingest)
├── ✅ Docker Compose containerization
└── ✅ Connection pool + idempotent migrations

Phase 2 — Authentication & Observability
├── [ ] JWT authentication (access + refresh tokens)
├── [ ] Role-based access control (Admin / Physician / Nurse / ReadOnly)
├── [ ] Audit log table (who changed what, when, before/after values)
├── [ ] Prometheus metrics endpoint (/metrics)
└── [ ] Grafana dashboard (query latency, pool usage, error rate)

Phase 3 — Clinical Intelligence
├── [ ] Real-time vital alerts (SpO₂ < 90%, HR > 150 bpm triggers)
├── [ ] Moving average vitals trend over configurable window
├── [ ] Anomaly detection using Z-score on patient-specific baselines
├── [ ] Automated discharge summary PDF generation (ReportLab)
└── [ ] Drug interaction checker API integration

Phase 4 — Interoperability & Scale
├── [ ] HL7 FHIR R4 resource endpoints (/fhir/Patient, /fhir/Observation)
├── [ ] HL7 v2 message ingestion via ETL extension
├── [ ] asyncpg migration for fully async DB operations
├── [ ] Redis caching for aggregate queries (TTL-based invalidation)
└── [ ] Multi-tenant support (hospital_id scoping on all tables)

Phase 5 — Operations
├── [ ] GitHub Actions CI/CD (lint → test → build → push)
├── [ ] Kubernetes Helm chart for production cluster deployment
├── [ ] Database read replicas for analytics workloads
└── [ ] Automated backup + point-in-time recovery (pg_basebackup)
```

---

## 🐳 Useful Docker Commands

```bash
# View live logs
docker compose logs -f app
docker compose logs -f db

# Open a PostgreSQL shell
docker compose exec db psql -U medtrack_user -d medtrack_db

# Check all tables
docker compose exec db psql -U medtrack_user -d medtrack_db \
  -c "\dt"

# Count records per table
docker compose exec db psql -U medtrack_user -d medtrack_db -c "
  SELECT
    'providers'        AS tbl, COUNT(*) FROM providers UNION ALL
  SELECT 'patients',          COUNT(*) FROM patients  UNION ALL
  SELECT 'vitals',            COUNT(*) FROM vitals    UNION ALL
  SELECT 'treatment_events',  COUNT(*) FROM treatment_events;
"

# Restart just the app (after code changes)
docker compose restart app

# Full reset (destroy all data)
docker compose down -v

# Rebuild and restart
docker compose up --build -d
```

---

## 📜 License

```
MIT License

Copyright (c) 2024 MedTrack Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
```

---

<div align="center">

**Built with precision for clinical data integrity.**

*If this project helped you, please consider giving it a ⭐ on GitHub.*

<br/>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=100&section=footer" width="100%"/>

</div>
