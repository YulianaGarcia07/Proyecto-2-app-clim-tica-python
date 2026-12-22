"""Tests for the external configuration loader."""

import json

import pytest

from climegreen import config


def write_config(tmp_path):
    """Write a small valid config.json in a temporary folder."""
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "base_url": "https://example.test/weather",
                "zones": [
                    {"name": "Centro", "city": "Madrid"},
                    {"name": "Norte", "city": "Madrid"},
                ],
            }
        ),
        encoding="utf-8",
    )
    return path


def test_load_config_reads_zones_and_base_url(tmp_path):
    loaded = config.load_config(write_config(tmp_path))

    assert loaded["base_url"] == "https://example.test/weather"
    assert config.zone_names(loaded) == ["Centro", "Norte"]
    assert config.get_zone("Norte", loaded)["city"] == "Madrid"


def test_load_config_missing_file_gives_clear_error(tmp_path):
    with pytest.raises(config.ConfigError, match="No se encontró"):
        config.load_config(tmp_path / "no-existe.json")


def test_get_api_key_reads_env_file(tmp_path, monkeypatch):
    env_path = tmp_path / ".env"
    env_path.write_text(
        "OPENWEATHER_API_KEY=clave-de-prueba\n", encoding="utf-8"
    )
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    monkeypatch.setattr(config, "ENV_PATH", env_path)

    assert config.get_api_key() == "clave-de-prueba"


def test_get_api_key_without_env_gives_clear_error(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    monkeypatch.setattr(config, "ENV_PATH", tmp_path / ".env")

    with pytest.raises(config.ConfigError, match="Falta OPENWEATHER_API_KEY"):
        config.get_api_key()


def test_get_api_config_injects_api_key(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_PATH", write_config(tmp_path))
    monkeypatch.setenv("OPENWEATHER_API_KEY", "clave-de-prueba")
    monkeypatch.setattr(config, "ENV_PATH", tmp_path / ".env")

    api_config = config.get_api_config()

    assert api_config["base_url"] == "https://example.test/weather"
    assert api_config["api_key"] == "clave-de-prueba"


def test_valid_zones_come_from_config_json():
    assert config.VALID_ZONES == config.zone_names()