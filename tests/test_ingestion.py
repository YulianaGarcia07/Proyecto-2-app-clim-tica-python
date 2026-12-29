"""Tests del flujo de ingesta automática del menú."""

import json

from climegreen.api_client import WeatherAPIError
from climegreen.ingestion import run_automatic_ingestion

ZONES = [
    {"name": "Centro", "city": "Madrid"},
    {"name": "Norte", "city": "Madrid"},
    {"name": "Sur", "city": "Toledo"},
]
API_CONFIG = {"api_key": "test-key", "base_url": "https://example.test/weather"}


def fake_normalize(payload, zone_name):
    """Construye el registro que devuelve normalize_weather."""
    return {
        "date": "2026-12-29",
        "zone": zone_name,
        "temperature": payload["main"]["temp"],
        "humidity": payload["main"]["humidity"],
        "wind": payload["wind"]["speed"] * 3.6,
        "rain": payload.get("rain", {}).get("1h"),
        "source": "openweather",
    }


def payload(temperature=36.0):
    return {
        "main": {"temp": temperature, "humidity": 40.0},
        "wind": {"speed": 5.0},
    }


def test_one_zone_is_ingested_end_to_end(tmp_path, capsys):
    path = tmp_path / "datos.json"
    calls = []

    def fake_fetch(city, config):
        calls.append((city, config))
        return payload()

    summary = run_automatic_ingestion(
        zones=[ZONES[0]],
        api_config=API_CONFIG,
        json_path=path,
        fetch_func=fake_fetch,
        normalize_func=fake_normalize,
    )

    assert summary == {"saved": 1, "duplicates": 0, "cached": 0, "errors": 0}
    assert calls == [("Madrid", API_CONFIG)]
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved[0]["zone"] == "Centro"
    assert saved[0]["source"] == "openweather"
    assert saved[0]["rain"] is None
    output = capsys.readouterr().out
    assert "Centro: registro guardado correctamente" in output
    assert "ALERTA AMARILLA" in output
    assert "Lluvia: sin dato" in output
    assert "1 guardados, 0 duplicados, 0 desde caché, 0 errores" in output


def test_failure_in_one_zone_does_not_stop_the_others(tmp_path, capsys):
    path = tmp_path / "datos.json"

    def fake_fetch(city, _config):
        if city == "Toledo":
            raise WeatherAPIError("OpenWeather no responde")
        return payload(temperature=20.0)

    summary = run_automatic_ingestion(
        zones=ZONES,
        api_config=API_CONFIG,
        json_path=path,
        fetch_func=fake_fetch,
        normalize_func=fake_normalize,
    )

    assert summary == {"saved": 2, "duplicates": 0, "cached": 0, "errors": 1}
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert [record["zone"] for record in saved] == ["Centro", "Norte"]
    output = capsys.readouterr().out
    assert "Sur: no se pudo contactar con OpenWeather" in output
    assert "2 guardados, 0 duplicados, 0 desde caché, 1 errores" in output


def test_second_ingestion_counts_duplicates(tmp_path, capsys):
    path = tmp_path / "datos.json"
    kwargs = {
        "zones": [ZONES[0]],
        "api_config": API_CONFIG,
        "json_path": path,
        "fetch_func": lambda _city, _config: payload(temperature=20.0),
        "normalize_func": fake_normalize,
    }

    assert run_automatic_ingestion(**kwargs)["saved"] == 1
    capsys.readouterr()
    summary = run_automatic_ingestion(**kwargs)

    assert summary == {"saved": 0, "duplicates": 1, "cached": 0, "errors": 0}
    assert len(json.loads(path.read_text(encoding="utf-8"))) == 1
    assert "0 guardados, 1 duplicados, 0 desde caché, 0 errores" in capsys.readouterr().out


def test_zones_in_the_same_city_reuse_one_api_call(tmp_path):
    calls = []

    def fake_fetch(city, _config):
        calls.append(city)
        return payload(temperature=20.0)

    summary = run_automatic_ingestion(
        zones=ZONES[:2],
        api_config=API_CONFIG,
        json_path=tmp_path / "datos.json",
        fetch_func=fake_fetch,
        normalize_func=fake_normalize,
    )

    assert summary["saved"] == 2
    assert calls == ["Madrid"]


def test_normal_automatic_data_shows_no_alerts(tmp_path, capsys):
    summary = run_automatic_ingestion(
        zones=[ZONES[0]],
        api_config=API_CONFIG,
        json_path=tmp_path / "datos.json",
        fetch_func=lambda _city, _config: {
            "main": {"temp": 12.0, "humidity": 60.0},
            "wind": {"speed": 5.0},
            "rain": {"1h": 0.0},
        },
        normalize_func=fake_normalize,
    )

    assert summary == {"saved": 1, "duplicates": 0, "cached": 0, "errors": 0}
    output = capsys.readouterr().out
    assert "Sin alertas meteorológicas activadas." in output
    assert "ALERTA" not in output


def test_duplicate_automatic_data_still_shows_alerts(tmp_path, capsys):
    kwargs = {
        "zones": [ZONES[0]],
        "api_config": API_CONFIG,
        "json_path": tmp_path / "datos.json",
        "fetch_func": lambda _city, _config: payload(temperature=41.0),
        "normalize_func": fake_normalize,
    }

    run_automatic_ingestion(**kwargs)
    capsys.readouterr()
    summary = run_automatic_ingestion(**kwargs)

    assert summary == {"saved": 0, "duplicates": 1, "cached": 0, "errors": 0}
    output = capsys.readouterr().out
    assert "duplicado" in output
    assert "ALERTA ROJA POR CALOR EXTREMO" in output
    assert "Lluvia: sin dato" in output


def test_offline_uses_latest_cached_record(tmp_path, capsys):
    path = tmp_path / "datos.json"
    history = [
        {
            "date": "2026-12-17",
            "zone": "Centro",
            "temperature": 8.0,
            "humidity": 80.0,
            "wind": 10.0,
            "rain": 0.0,
            "source": "openweather",
        },
        {
            "date": "2026-12-18",
            "zone": "Centro",
            "temperature": 9.39,
            "humidity": 91.0,
            "wind": 25.92,
            "rain": None,
            "source": "openweather",
        },
    ]
    path.write_text(json.dumps(history), encoding="utf-8")

    def fake_fetch(city, _config):
        raise WeatherAPIError("No se pudo conectar con OpenWeather.")

    summary = run_automatic_ingestion(
        zones=[ZONES[0]],
        api_config=API_CONFIG,
        json_path=path,
        fetch_func=fake_fetch,
        normalize_func=fake_normalize,
    )

    assert summary == {"saved": 0, "duplicates": 0, "cached": 1, "errors": 0}
    output = capsys.readouterr().out
    assert "Se usa como caché el último registro guardado, del 2026-12-18" in output
    assert "1 desde caché" in output
    # La caché no escribe nada nuevo en el histórico.
    assert json.loads(path.read_text(encoding="utf-8")) == history


def test_offline_without_cache_reports_clear_error(tmp_path, capsys):
    path = tmp_path / "datos.json"

    def fake_fetch(city, _config):
        raise WeatherAPIError("No se pudo conectar con OpenWeather.")

    summary = run_automatic_ingestion(
        zones=[ZONES[0]],
        api_config=API_CONFIG,
        json_path=path,
        fetch_func=fake_fetch,
        normalize_func=fake_normalize,
    )

    assert summary == {"saved": 0, "duplicates": 0, "cached": 0, "errors": 1}
    output = capsys.readouterr().out
    assert "no hay registros guardados de esta zona" in output


def test_failed_city_is_not_called_again_for_other_zones(tmp_path):
    path = tmp_path / "datos.json"
    calls = []

    def fake_fetch(city, _config):
        calls.append(city)
        raise WeatherAPIError("No se pudo conectar con OpenWeather.")

    summary = run_automatic_ingestion(
        zones=ZONES[:2],
        api_config=API_CONFIG,
        json_path=path,
        fetch_func=fake_fetch,
        normalize_func=fake_normalize,
    )

    assert calls == ["Madrid"]
    assert summary["errors"] == 2