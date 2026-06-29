"""
database.py — Connection pool management using psycopg2.pool.ThreadedConnectionPool.

All application code should call get_connection() / release_connection()
rather than creating raw connections, ensuring efficient reuse.
"""

import os
import logging
from contextlib import contextmanager
from psycopg2 import pool, OperationalError

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# Configuration (read from environment — set by Docker Compose)
# ─────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     int(os.getenv("DB_PORT", "5432")),
    "dbname":   os.getenv("DB_NAME",     "medtrack_db"),
    "user":     os.getenv("DB_USER",     "medtrack_user"),
    "password": os.getenv("DB_PASSWORD", "medtrack_pass"),
}

POOL_MIN_CONN = int(os.getenv("POOL_MIN_CONN", "2"))
POOL_MAX_CONN = int(os.getenv("POOL_MAX_CONN", "10"))

# Global singleton pool — initialised on first import
_connection_pool: pool.ThreadedConnectionPool | None = None


def init_pool() -> None:
    """
    Initialise the ThreadedConnectionPool.
    Called once at application startup (see app/main.py lifespan).
    """
    global _connection_pool
    if _connection_pool is not None:
        return  # Already initialised
    try:
        _connection_pool = pool.ThreadedConnectionPool(
            minconn=POOL_MIN_CONN,
            maxconn=POOL_MAX_CONN,
            **DB_CONFIG,
        )
        logger.info(
            "Database connection pool initialised (min=%d, max=%d).",
            POOL_MIN_CONN,
            POOL_MAX_CONN,
        )
    except OperationalError as exc:
        logger.critical("Failed to create database connection pool: %s", exc)
        raise


def close_pool() -> None:
    """Gracefully close all connections in the pool on shutdown."""
    global _connection_pool
    if _connection_pool:
        _connection_pool.closeall()
        _connection_pool = None
        logger.info("Database connection pool closed.")


def get_connection():
    """
    Retrieve a connection from the pool.
    Caller is responsible for releasing it via release_connection().
    """
    if _connection_pool is None:
        raise RuntimeError("Connection pool not initialised. Call init_pool() first.")
    return _connection_pool.getconn()


def release_connection(conn) -> None:
    """Return a connection to the pool."""
    if _connection_pool and conn:
        _connection_pool.putconn(conn)


@contextmanager
def get_db_cursor(commit: bool = False):
    """
    Context manager that yields a psycopg2 cursor.
    Handles connection acquisition, error rollback, and pool release automatically.

    Usage:
        with get_db_cursor(commit=True) as cur:
            cur.execute("INSERT INTO ...", (...))
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            yield cur
            if commit:
                conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        release_connection(conn)


def check_db_health() -> bool:
    """
    Perform a lightweight connectivity check.
    Returns True if the database is reachable, False otherwise.
    """
    try:
        with get_db_cursor() as cur:
            cur.execute("SELECT 1")
        return True
    except Exception as exc:
        logger.error("DB health check failed: %s", exc)
        return False
