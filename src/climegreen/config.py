"""Centralized configuration for ClimeGreen."""

import json
import os
from pathlib import Path
from typing import Any

ROOT = next(
    (
        parent
        for parent in Path(__file__).resolve().parents
        if (parent / "pyproject.toml").is_file()
    ),
    Path.cwd(),
)
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

CSV_PATH = RAW_DIR / "datos_meteorologicos_prueba.csv"
JSON_PATH = PROCESSED_DIR / "datos.json"
CONFIG_PATH = ROOT / "config.json"
ENV_PATH = ROOT / ".env"

DEFAULT_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
DEFAULT_VALID_ZONES = ["Centro", "Norte", "Sur", "Este", "Oeste"]


class ConfigError(Exception):
    """Error claro de configuración externa."""


def load_config(path: Path | None = None) -> dict[str, Any]:
    """Load and validate the external configuration from ``config.json``."""
    path = path if path is not None else CONFIG_PATH
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(
            f"No se encontró el archivo de configuración: {path}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(
            f"El archivo de configuración no es un JSON válido: {path}"
        ) from exc

    if not isinstance(config, dict):
        raise ConfigError("config.json debe contener un objeto JSON.")

    zones = config.get("zones")
    if not isinstance(zones, list) or not zones:
        raise ConfigError("config.json debe definir al menos una zona.")

    for zone in zones:
        if not isinstance(zone, dict) or not zone.get("name") or not zone.get("city"):
            raise ConfigError(
                "Cada zona de config.json debe tener 'name' y 'city'."
            )

    config.setdefault("base_url", DEFAULT_BASE_URL)
    return config


def zone_names(config: dict[str, Any] | None = None) -> list[str]:
    """Return the configured zone names in order."""
    config = config if config is not None else load_config()
    return [zone["name"] for zone in config["zones"]]


def get_zone(name: str, config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return the configuration of one zone by name."""
    config = config if config is not None else load_config()
    for zone in config["zones"]:
        if zone["name"] == name:
            return zone
    raise ConfigError(f"Zona no configurada en config.json: {name}")


def get_api_key() -> str:
    """Return the OpenWeather API key loaded from the local ``.env`` file."""
    try:
        from dotenv import load_dotenv
    except ImportError as exc:
        raise ConfigError(
            "Falta python-dotenv. Instala las dependencias del proyecto."
        ) from exc

    load_dotenv(ENV_PATH)
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if not api_key:
        raise ConfigError(
            "Falta OPENWEATHER_API_KEY. Copia .env.example a .env "
            "y añade tu clave de OpenWeatherMap."
        )
    return api_key


def get_api_config() -> dict[str, Any]:
    """Return the configuration expected by the OpenWeather API client."""
    return {**load_config(), "api_key": get_api_key()}


try:
    VALID_ZONES = zone_names()
except ConfigError:
    VALID_ZONES = DEFAULT_VALID_ZONES