"""Fetch tennis complexes and venues from SportRadar."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.helpers import SportRadarClient, save_json
from utils.logger import logger


def fetch_complexes() -> dict:
    """Fetch complexes and save the raw response to data/complexes.json."""
    client = SportRadarClient()
    payload = client.fetch("complexes")
    save_json(payload, "complexes.json")
    logger.info("Fetched %s complexes", len(payload.get("complexes", [])))
    return payload


if __name__ == "__main__":
    fetch_complexes()
