"""Database connection helpers for MySQL and SQLAlchemy."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import QueuePool

from utils.helpers import get_env, require_env
from utils.logger import logger


load_dotenv(PROJECT_ROOT / ".env")


def build_database_url(include_database: bool = True) -> URL:
    """Build a SQLAlchemy MySQL connection URL from environment variables."""
    host = get_env("DB_HOST", "localhost")
    port = int(get_env("DB_PORT", "3306") or 3306)
    user = require_env("DB_USER")
    password = require_env("DB_PASSWORD")
    database = require_env("DB_NAME") if include_database else None

    return URL.create(
        drivername="mysql+pymysql",
        username=user,
        password=password,
        host=host,
        port=port,
        database=database,
        query={"charset": "utf8mb4"},
    )


@lru_cache(maxsize=2)
def get_engine(include_database: bool = True) -> Engine:
    """Return a pooled SQLAlchemy engine."""
    url = build_database_url(include_database=include_database)
    return create_engine(
        url,
        poolclass=QueuePool,
        pool_size=5,
        max_overflow=5,
        pool_pre_ping=True,
        future=True,
    )


def test_connection() -> bool:
    """Validate that the configured database is reachable."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Database connection test succeeded")
        return True
    except SQLAlchemyError:
        logger.exception("Database connection test failed")
        return False


def read_sql_file(path: Path) -> str:
    """Read an SQL script with UTF-8 encoding."""
    return path.read_text(encoding="utf-8")


def execute_sql_script(engine: Engine, sql_script: str) -> None:
    """Execute a multi-statement SQL script safely."""
    statements = [statement.strip() for statement in sql_script.split(";") if statement.strip()]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
    logger.info("Executed %s SQL statements", len(statements))
