"""Parse JSON API responses and populate normalized MySQL tables."""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import MetaData, Table, text
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.engine import Connection
from sqlalchemy.exc import SQLAlchemyError

from database.db_connection import execute_sql_script, get_engine, read_sql_file
from utils.helpers import clean_text, load_json, maybe_text, require_env, to_int
from utils.logger import logger


SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"


def _upsert_rows(
    connection: Connection,
    table: Table,
    rows: list[dict[str, Any]],
    update_columns: list[str],
    batch_size: int = 500,
) -> int:
    """Insert rows with MySQL ON DUPLICATE KEY UPDATE semantics."""
    if not rows:
        return 0

    for start in range(0, len(rows), batch_size):
        batch = rows[start : start + batch_size]
        statement = mysql_insert(table).values(batch)
        update_map = {column: statement.inserted[column] for column in update_columns}
        upsert_statement = statement.on_duplicate_key_update(**update_map)
        connection.execute(upsert_statement)

    logger.info("Upserted %s rows into %s", len(rows), table.name)
    return len(rows)


def parse_competitions(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize competition JSON into categories and competitions."""
    categories: dict[str, dict[str, Any]] = {}
    competitions: dict[str, dict[str, Any]] = {}

    for item in payload.get("competitions", []):
        if not isinstance(item, dict):
            logger.warning("Skipping invalid competition row: %r", item)
            continue

        competition_id = maybe_text(item.get("id"))
        if not competition_id:
            logger.warning("Skipping competition without id: %r", item)
            continue

        category = item.get("category") or {}
        category_id = maybe_text(category.get("id")) or "unknown"
        category_name = clean_text(category.get("name"), "Unknown")

        categories[category_id] = {
            "category_id": category_id,
            "category_name": category_name,
        }
        competitions[competition_id] = {
            "competition_id": competition_id,
            "competition_name": clean_text(item.get("name"), "Unknown Competition"),
            "category_id": category_id,
            "type": maybe_text(item.get("type")),
            "gender": maybe_text(item.get("gender")),
            "parent_id": maybe_text(item.get("parent_id")),
        }

    known_competition_ids = set(competitions)
    for row in competitions.values():
        if row["parent_id"] not in known_competition_ids:
            row["parent_id"] = None

    return list(categories.values()), list(competitions.values())


def parse_complexes(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize complexes JSON into complexes and venues."""
    complexes: dict[str, dict[str, Any]] = {}
    venues: dict[str, dict[str, Any]] = {}

    for item in payload.get("complexes", []):
        if not isinstance(item, dict):
            logger.warning("Skipping invalid complex row: %r", item)
            continue

        complex_id = maybe_text(item.get("id"))
        if not complex_id:
            logger.warning("Skipping complex without id: %r", item)
            continue

        complexes[complex_id] = {
            "complex_id": complex_id,
            "complex_name": clean_text(item.get("name"), "Unknown Complex"),
        }

        for venue in item.get("venues", []) or []:
            if not isinstance(venue, dict):
                logger.warning("Skipping invalid venue row: %r", venue)
                continue
            venue_id = maybe_text(venue.get("id"))
            if not venue_id:
                logger.warning("Skipping venue without id under complex %s", complex_id)
                continue
            venues[venue_id] = {
                "venue_id": venue_id,
                "venue_name": clean_text(venue.get("name"), "Unknown Venue"),
                "city_name": clean_text(venue.get("city_name"), "Unknown"),
                "country_name": clean_text(venue.get("country_name"), "Unknown"),
                "timezone": clean_text(venue.get("timezone"), "Unknown"),
                "complex_id": complex_id,
            }

    return list(complexes.values()), list(venues.values())


def parse_rankings(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize doubles rankings JSON into competitors and ranking rows."""
    competitors: dict[str, dict[str, Any]] = {}
    rankings: dict[str, dict[str, Any]] = {}

    for group in payload.get("rankings", []):
        rows = group.get("competitor_rankings", []) if isinstance(group, dict) else []
        for row in rows:
            if not isinstance(row, dict):
                logger.warning("Skipping invalid ranking row: %r", row)
                continue

            competitor = row.get("competitor") or {}
            competitor_id = maybe_text(competitor.get("id"))
            if not competitor_id:
                logger.warning("Skipping ranking without competitor id: %r", row)
                continue

            competitors[competitor_id] = {
                "competitor_id": competitor_id,
                "name": clean_text(competitor.get("name"), "Unknown Competitor"),
                "country": clean_text(competitor.get("country"), "Unknown"),
                "country_code": clean_text(competitor.get("country_code"), "UNK")[:3].upper(),
            }
            rankings[competitor_id] = {
                "competitor_id": competitor_id,
                "rank": to_int(row.get("rank")),
                "movement": to_int(row.get("movement")),
                "points": to_int(row.get("points")),
            }

    return list(competitors.values()), list(rankings.values())


def create_database_and_tables() -> None:
    """Create the MySQL database and all normalized tables."""
    engine = get_engine(include_database=False)
    database_name = require_env("DB_NAME")
    logger.info("Creating database and tables using %s", SCHEMA_PATH)
    sql_script = read_sql_file(SCHEMA_PATH).replace("{DB_NAME}", database_name)
    execute_sql_script(engine, sql_script)
    app_engine = get_engine(include_database=True)
    with app_engine.begin() as connection:
        stale_indexes = connection.execute(
            text(
                """
                SELECT index_name
                FROM information_schema.statistics
                WHERE table_schema = :database_name
                  AND table_name = 'complexes'
                  AND index_name = 'uq_complexes_complex_name'
                LIMIT 1
                """
            ),
            {"database_name": database_name},
        ).fetchall()
        if stale_indexes:
            connection.execute(text("DROP INDEX uq_complexes_complex_name ON complexes"))
            logger.info("Dropped stale unique index uq_complexes_complex_name")
    logger.info("Database schema created successfully for database %s", database_name)


def populate_database() -> dict[str, int]:
    """Populate every table from JSON files in a single transaction."""
    start = time.perf_counter()
    competitions_payload = load_json("competitions.json")
    complexes_payload = load_json("complexes.json")
    rankings_payload = load_json("rankings.json")

    categories, competitions = parse_competitions(competitions_payload)
    complexes, venues = parse_complexes(complexes_payload)
    competitors, rankings = parse_rankings(rankings_payload)

    engine = get_engine(include_database=True)
    metadata = MetaData()
    tables = {
        name: Table(name, metadata, autoload_with=engine)
        for name in (
            "categories",
            "competitions",
            "complexes",
            "venues",
            "competitors",
            "competitor_rankings",
        )
    }

    counts: dict[str, int] = {}
    try:
        with engine.begin() as connection:
            counts["categories"] = _upsert_rows(
                connection,
                tables["categories"],
                categories,
                ["category_name"],
            )
            counts["competitions"] = _upsert_rows(
                connection,
                tables["competitions"],
                competitions,
                ["competition_name", "category_id", "type", "gender", "parent_id"],
            )
            counts["complexes"] = _upsert_rows(
                connection,
                tables["complexes"],
                complexes,
                ["complex_name"],
            )
            counts["venues"] = _upsert_rows(
                connection,
                tables["venues"],
                venues,
                ["venue_name", "city_name", "country_name", "timezone", "complex_id"],
            )
            counts["competitors"] = _upsert_rows(
                connection,
                tables["competitors"],
                competitors,
                ["name", "country", "country_code"],
            )
            counts["competitor_rankings"] = _upsert_rows(
                connection,
                tables["competitor_rankings"],
                rankings,
                ["rank", "movement", "points"],
            )
            connection.execute(text("ANALYZE TABLE categories, competitions, complexes, venues, competitors, competitor_rankings"))
    except SQLAlchemyError:
        logger.exception("Database population failed; transaction rolled back")
        raise

    elapsed = time.perf_counter() - start
    logger.info("Database population completed in %.2fs: %s", elapsed, counts)
    return counts


if __name__ == "__main__":
    create_database_and_tables()
    populate_database()
