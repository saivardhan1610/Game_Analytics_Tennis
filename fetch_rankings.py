"""Fetch doubles competitor rankings from SportRadar."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.helpers import SportRadarClient, save_json
from utils.logger import logger


def fetch_rankings() -> dict:
    """Fetch doubles competitor rankings and save to data/rankings.json."""
    client = SportRadarClient()
    payload = client.fetch("double_competitors_rankings")
    save_json(payload, "rankings.json")
    ranking_groups = payload.get("rankings", [])
    total_rows = sum(len(group.get("competitor_rankings", [])) for group in ranking_groups)
    logger.info("Fetched %s doubles competitor ranking rows", total_rows)
    return payload


if __name__ == "__main__":
    fetch_rankings()
