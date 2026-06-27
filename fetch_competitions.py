"""Fetch all tennis competitions from SportRadar."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.helpers import SportRadarClient, save_json
from utils.logger import logger


def fetch_competitions() -> dict:
    """Fetch competitions and save the raw response to data/competitions.json."""
    client = SportRadarClient()
    payload = client.fetch("competitions")
    save_json(payload, "competitions.json")
    logger.info("Fetched %s competitions", len(payload.get("competitions", [])))
    return payload


if __name__ == "__main__":
    fetch_competitions()
