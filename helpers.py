"""Reusable helpers for API extraction, JSON parsing, and file IO."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from utils.logger import logger


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_TIMEOUT_SECONDS = 90

load_dotenv(PROJECT_ROOT / ".env")


class ConfigurationError(RuntimeError):
    """Raised when required runtime configuration is missing."""


class SportRadarAPIError(RuntimeError):
    """Raised when the SportRadar API returns an invalid or failed response."""


def get_env(name: str, default: str | None = None) -> str | None:
    """Read an environment variable with an optional default."""
    value = os.getenv(name, default)
    return value.strip() if isinstance(value, str) else value


def require_env(name: str) -> str:
    """Read a required environment variable or raise a clear error."""
    value = get_env(name)
    if not value:
        raise ConfigurationError(
            f"Missing required environment variable: {name}. "
            "Create a .env file from .env.example and fill it in."
        )
    return value


def ensure_data_dir() -> None:
    """Create the data folder if it does not already exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def save_json(payload: dict[str, Any], file_name: str) -> Path:
    """Persist an API response as formatted JSON in the data directory."""
    ensure_data_dir()
    output_path = DATA_DIR / file_name
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)
    logger.info("Saved JSON response to %s", output_path)
    return output_path


def load_json(file_name: str) -> dict[str, Any]:
    """Load a JSON file from the data directory with validation."""
    path = DATA_DIR / file_name
    try:
        with path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"JSON file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError(f"Expected top-level JSON object in {path}.")
    return payload


def to_int(value: Any, default: int = 0) -> int:
    """Safely convert API values to integers."""
    if value in (None, ""):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        logger.warning("Could not convert value to int: %r", value)
        return default


def clean_text(value: Any, default: str = "Unknown") -> str:
    """Normalize free-text fields while keeping database constraints happy."""
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


def maybe_text(value: Any) -> str | None:
    """Return stripped text or None for optional string fields."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


class SportRadarClient:
    """Small production-oriented client for SportRadar Tennis API feeds."""

    def __init__(
        self,
        api_key: str | None = None,
        access_level: str | None = None,
        language_code: str | None = None,
        response_format: str | None = None,
        timeout: int = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.api_key = api_key or require_env("API_KEY")
        self.access_level = access_level or get_env("SPORTRADAR_ACCESS_LEVEL", "trial")
        self.language_code = language_code or get_env("SPORTRADAR_LANGUAGE_CODE", "en")
        self.response_format = response_format or get_env("SPORTRADAR_FORMAT", "json")
        self.timeout = int(get_env("SPORTRADAR_TIMEOUT_SECONDS", str(timeout)) or timeout)
        self.auth_mode = get_env("SPORTRADAR_AUTH_MODE", "query")
        self.base_url = (
            f"https://api.sportradar.com/tennis/{self.access_level}/v3/"
            f"{self.language_code}"
        )
        self.session = self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        retry_strategy = Retry(
            total=4,
            connect=4,
            read=4,
            backoff_factor=1.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
            respect_retry_after_header=True,
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session = requests.Session()
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        session.headers.update(
            {
                "Accept": "application/json",
                "User-Agent": "GameAnalyticsTennis/1.0",
            }
        )
        return session

    def _request_kwargs(self) -> dict[str, Any]:
        if self.auth_mode == "header":
            return {"headers": {"x-api-key": self.api_key}}
        return {"params": {"api_key": self.api_key}}

    def fetch(self, endpoint_name: str) -> dict[str, Any]:
        """Fetch one endpoint and return decoded JSON."""
        endpoint = f"{endpoint_name}.{self.response_format}"
        url = f"{self.base_url}/{endpoint}"
        request_kwargs = self._request_kwargs()
        start = time.perf_counter()
        logger.info("Calling SportRadar endpoint %s", endpoint)

        try:
            response = self.session.get(url, timeout=self.timeout, **request_kwargs)
        except requests.Timeout as exc:
            logger.exception("SportRadar request timed out for %s", endpoint)
            raise SportRadarAPIError(f"API timeout while calling {endpoint}.") from exc
        except requests.ConnectionError as exc:
            logger.exception("SportRadar connection failure for %s", endpoint)
            raise SportRadarAPIError(f"API connection failure while calling {endpoint}.") from exc
        except requests.RequestException as exc:
            logger.exception("SportRadar request failed for %s", endpoint)
            raise SportRadarAPIError(f"API request failed while calling {endpoint}.") from exc

        elapsed = time.perf_counter() - start
        logger.info(
            "SportRadar endpoint %s returned HTTP %s in %.2fs",
            endpoint,
            response.status_code,
            elapsed,
        )

        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After", "unknown")
            raise SportRadarAPIError(
                f"Rate limit reached for {endpoint}. Retry-After: {retry_after}."
            )

        if not response.ok:
            raise SportRadarAPIError(
                f"API call failed for {endpoint}: HTTP {response.status_code} - "
                f"{response.text[:300]}"
            )

        try:
            payload = response.json()
        except ValueError as exc:
            logger.exception("Invalid JSON response for %s", endpoint)
            raise SportRadarAPIError(f"Invalid JSON returned by {endpoint}.") from exc

        if not isinstance(payload, dict):
            raise SportRadarAPIError(f"Unexpected response shape from {endpoint}.")
        return payload
