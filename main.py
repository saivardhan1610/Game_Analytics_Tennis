"""End-to-end pipeline runner for Tennis Game Analytics."""

from __future__ import annotations

import argparse
import time

from api.fetch_competitions import fetch_competitions
from api.fetch_complexes import fetch_complexes
from api.fetch_rankings import fetch_rankings
from database.insert_data import create_database_and_tables, populate_database
from utils.logger import logger


def fetch_all_feeds() -> None:
    """Fetch every required SportRadar feed and persist raw JSON."""
    fetch_competitions()
    fetch_complexes()
    fetch_rankings()


def run_pipeline(skip_fetch: bool = False, skip_schema: bool = False) -> None:
    """Run API extraction, schema creation, and database population."""
    start = time.perf_counter()
    if not skip_fetch:
        fetch_all_feeds()
    else:
        logger.info("Skipping API fetch; using existing JSON files in data/")

    if not skip_schema:
        create_database_and_tables()
    else:
        logger.info("Skipping schema creation")

    counts = populate_database()
    elapsed = time.perf_counter() - start
    logger.info("Pipeline completed in %.2fs", elapsed)
    print("Pipeline completed successfully.")
    print("Rows processed:")
    for table_name, count in counts.items():
        print(f"  - {table_name}: {count}")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Fetch SportRadar Tennis API data and load the MySQL warehouse."
    )
    parser.add_argument(
        "--skip-fetch",
        action="store_true",
        help="Use existing JSON files from data/ instead of calling the API.",
    )
    parser.add_argument(
        "--skip-schema",
        action="store_true",
        help="Skip database and table creation before loading data.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(skip_fetch=args.skip_fetch, skip_schema=args.skip_schema)
