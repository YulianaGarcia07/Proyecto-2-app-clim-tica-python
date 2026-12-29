"""Tests para la normalización de payloads de OpenWeatherMap."""

import copy
import json
from pathlib import Path

import pytest

from climegreen.normalization import NormalizationError, normalize_weather

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "openweather_ejemplo.json"


def load_fixture():
    """Carga el payload de ejemplo real de OpenWeatherMap."""
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def test_fixture_normalizes_to_internal_schema():
    record = normalize_weather(load_fixture(), "Centro")

    assert record == {
        "date": "2026-12-18",
        "zone": "Centro",
        "temperature": 9.39,
        "humidity": 91.0,
        "wind": 25.92,  # 7.2 m/s * 3.6
        "rain": None,
        "source": "openweather",
    }


def test_absent_rain_stays_none():
    payload = load_fixture()
    assert "rain" not in payload

    assert normalize_weather(payload, "Centro")["rain"] is None


def test_present_rain_is_kept_as_float():
    payload = load_fixture()
    payload["rain"] = {"1h": 2}

    assert normalize_weather(payload, "Centro")["rain"] == 2.0


def test_missing_required_field_gives_clear_error():
    payload = load_fixture()
    del payload["main"]["temp"]

    with pytest.raises(NormalizationError, match="main.temp"):
        normalize_weather(payload, "Centro")


def test_numeric_types_are_floats():
    record = normalize_weather(load_fixture(), "Centro")

    assert isinstance(record["temperature"], float)
    assert isinstance(record["humidity"], float)
    assert isinstance(record["wind"], float)


def test_date_uses_location_timezone():
    payload = load_fixture()
    # 2026-12-18 23:30 UTC esta lista 2026-12-19 en Madrid (UTC+1).
    payload["dt"] = 1797637800
    payload["timezone"] = 3600

    assert normalize_weather(payload, "Centro")["date"] == "2026-12-19"


def test_invalid_zone_gives_clear_error():
    with pytest.raises(NormalizationError, match="Zona no válida"):
        normalize_weather(load_fixture(), "Afueras")