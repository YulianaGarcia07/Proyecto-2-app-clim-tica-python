"""Automatic ingestion of OpenWeather data for the configured zones."""

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from .alerts import evaluate_record, format_alert_block
from .api_client import fetch_weather
from .config import JSON_PATH, ConfigError, get_api_config
from .storage import save_record

Record = dict[str, Any]
FetchFunction = Callable[[str, Mapping[str, Any]], dict[str, Any]]
NormalizeFunction = Callable[[dict[str, Any], str], Record]
SaveFunction = Callable[[str | Path, Record], bool]
PrintFunction = Callable[[str], None]


def _load_normalize_function() -> NormalizeFunction:
    """Load William's normalizer once task #9 is merged into develop."""
    try:
        from .normalization import normalize_weather
    except ImportError as error:
        raise RuntimeError(
            "Falta la normalización de la tarea #9 "
            "(normalize_weather en normalization.py)."
        ) from error
    return normalize_weather


def _alerts_for_record(record: Record) -> list[str]:
    """Evaluate an automatic record with the same rules as a manual one."""
    alerts = evaluate_record(record)
    if record.get("rain") is None:
        alerts.append("Lluvia: sin dato de OpenWeather.")
    return alerts


def _print_alerts(record: Record, zone_name: str, print_func: PrintFunction) -> None:
    """Show the alerts for one automatic record, saved or duplicate."""
    try:
        print_func(format_alert_block(_alerts_for_record(record), zone=zone_name))
    except (KeyError, TypeError, ValueError) as error:
        print_func(f"{zone_name}: no se pudieron evaluar las alertas ({error}).")


def run_automatic_ingestion(
    zones: Sequence[Mapping[str, Any]] | None = None,
    api_config: Mapping[str, Any] | None = None,
    json_path: str | Path = JSON_PATH,
    fetch_func: FetchFunction = fetch_weather,
    normalize_func: NormalizeFunction | None = None,
    save_func: SaveFunction = save_record,
    print_func: PrintFunction = print,
) -> dict[str, int]:
    """Ingest every configured zone and return a saved/duplicate/error summary.

    A failure in one zone is reported and counted, but it does not stop the
    remaining zones. Zones sharing the same city reuse one API response, so
    the five Madrid zones do not spend five identical OpenWeather calls.
    """
    summary = {"saved": 0, "duplicates": 0, "errors": 0}

    try:
        if zones is None or api_config is None:
            config = get_api_config()
            if zones is None:
                zones = config["zones"]
            if api_config is None:
                api_config = config
        if normalize_func is None:
            normalize_func = _load_normalize_function()
    except (ConfigError, RuntimeError, KeyError, TypeError) as error:
        summary["errors"] += 1
        print_func(f"\nError: no se pudo iniciar la ingesta automática ({error}).")
        print_func(_format_summary(summary))
        return summary

    print_func("\n--- Ingesta automática ---")
    payloads_by_city: dict[str, dict[str, Any]] = {}

    for zone in zones:
        zone_name = str(zone.get("name", "")).strip()
        city = str(zone.get("city") or zone_name).strip()
        if not zone_name or not city:
            summary["errors"] += 1
            print_func("Error: hay una zona mal configurada en config.json.")
            continue

        try:
            if city not in payloads_by_city:
                payloads_by_city[city] = fetch_func(city, api_config)
            record = normalize_func(payloads_by_city[city], zone_name)
            saved = save_func(json_path, record)
        except Exception as error:  # One zone must not stop the others.
            summary["errors"] += 1
            print_func(f"{zone_name}: error, no se ha guardado ({error}).")
            continue

        if not saved:
            summary["duplicates"] += 1
            print_func(
                f"{zone_name}: duplicado, ya existía un registro automático "
                "para esa fecha y zona."
            )
            _print_alerts(record, zone_name, print_func)
            continue

        summary["saved"] += 1
        print_func(f"{zone_name}: registro guardado correctamente.")
        _print_alerts(record, zone_name, print_func)

    print_func(_format_summary(summary))
    return summary


def _format_summary(summary: Mapping[str, int]) -> str:
    """Return the final, easy-to-read ingestion summary."""
    return (
        "\nResumen de la ingesta automática: "
        f"{summary['saved']} guardados, "
        f"{summary['duplicates']} duplicados, "
        f"{summary['errors']} errores."
    )
