"""
main.py — FastAPI application entry point.

Registers all routers, manages connection pool lifecycle via lifespan,
and exposes the /health endpoint.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import init_pool, close_pool, check_db_health
from app.routers import patients, vitals, treatments, providers

# ─────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# Lifespan — startup / shutdown
# ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("MedTrack API starting up — initialising connection pool …")
    init_pool()
    yield
    logger.info("MedTrack API shutting down — closing connection pool …")
    close_pool()


# ─────────────────────────────────────────────────────────────
# Application
# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="MedTrack — Clinical Data Infrastructure API",
    description=(
        "A production-ready REST API for managing clinical records: patients, "
        "vitals time-series, treatment events, and healthcare provider associations. "
        "Built with FastAPI, PostgreSQL 15, and raw parameterized SQL queries."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow all origins for local development (tighten in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────
# Routers
# ─────────────────────────────────────────────────────────────
app.include_router(patients.router,   prefix="/patients",   tags=["Patients"])
app.include_router(vitals.router,     prefix="/vitals",     tags=["Vitals"])
app.include_router(treatments.router, prefix="/treatments", tags=["Treatments"])
app.include_router(providers.router,  prefix="/providers",  tags=["Providers"])


# ─────────────────────────────────────────────────────────────
# Health endpoint
# ─────────────────────────────────────────────────────────────
@app.get(
    "/health",
    tags=["System"],
    summary="Health check — verifies DB connectivity",
    response_model=dict,
)
def health_check():
    """
    Returns the operational status of the API and database connection.
    HTTP 200 → healthy; HTTP 503 → database unreachable.
    """
    db_ok = check_db_health()
    payload = {
        "status": "ok" if db_ok else "degraded",
        "db":     "connected" if db_ok else "unreachable",
    }
    status_code = 200 if db_ok else 503
    return JSONResponse(content=payload, status_code=status_code)


@app.get("/", tags=["System"], include_in_schema=False)
def root():
    return {
        "service": "MedTrack Clinical Data Infrastructure",
        "version": "1.0.0",
        "docs":    "/docs",
        "health":  "/health",
    }
