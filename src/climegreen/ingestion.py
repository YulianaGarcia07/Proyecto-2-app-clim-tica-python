"""Ingesta automática de datos de OpenWeather para las zonas configuradas."""

from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from .alerts import evaluate_record, format_alert_block
from .api_client import WeatherAPIError, fetch_weather
from .config import JSON_PATH, ConfigError, get_api_config
from .storage import load_data, save_record

Record = dict[str, Any]
FetchFunction = Callable[[str, Mapping[str, Any]], dict[str, Any]]
NormalizeFunction = Callable[[dict[str, Any], str], Record]
SaveFunction = Callable[[str | Path, Record], bool]
PrintFunction = Callable[[str], None]


def _load_normalize_function() -> NormalizeFunction:
    """Carga el normalizador de la tarea #9 desde normalization.py."""
    try:
        from .normalization import normalize_weather
    except ImportError as error:
        raise RuntimeError(
            "Falta la normalización de la tarea #9 "
            "(normalize_weather en normalization.py)."
        ) from error
    return normalize_weather


def _alerts_for_record(record: Record) -> list[str]:
    """Evalúa un registro automático con las mismas reglas que uno manual."""
    alerts = evaluate_record(record)
    if record.get("rain") is None:
        alerts.append("Lluvia: sin dato de OpenWeather.")
    return alerts


def _print_alerts(record: Record, zone_name: str, print_func: PrintFunction) -> None:
    """Muestra las alertas de un registro automático, guardado o duplicado."""
    try:
        print_func(format_alert_block(_alerts_for_record(record), zone=zone_name))
    except (KeyError, TypeError, ValueError) as error:
        print_func(f"{zone_name}: no se pudieron evaluar las alertas ({error}).")


def _record_date(record: Record) -> str:
    """Devuelve la fecha en ISO, venga en ISO o en formato DD/MM/YYYY."""
    text = str(record.get("date", "")).strip()
    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, date_format).date().isoformat()
        except ValueError:
            continue
    return text


def _latest_cached_record(
    json_path: str | Path,
    zone_name: str,
) -> Record | None:
    """Devuelve el registro guardado más reciente de una zona, si lo hay.

    El JSON histórico hace también de caché sin conexión: cuando
    OpenWeather no responde, la app sigue trabajando con el último
    registro conocido en vez de caerse o inventar datos.
    """
    records = [
        record
        for record in load_data(json_path)
        if str(record.get("zone", "")).strip().casefold()
        == zone_name.casefold()
    ]
    if not records:
        return None
    return max(records, key=_record_date)


def run_automatic_ingestion(
    zones: Sequence[Mapping[str, Any]] | None = None,
    api_config: Mapping[str, Any] | None = None,
    json_path: str | Path = JSON_PATH,
    fetch_func: FetchFunction = fetch_weather,
    normalize_func: NormalizeFunction | None = None,
    save_func: SaveFunction = save_record,
    print_func: PrintFunction = print,
) -> dict[str, int]:
    """Ingesta cada zona configurada y devuelve el resumen de la pasada.

    Un fallo en una zona se avisa y se cuenta, pero no para las demás.
    Las zonas que comparten ciudad reutilizan una sola respuesta de la
    API, para que las cinco zonas de Madrid no gasten cinco llamadas
    iguales. Cuando la API no responde, se enseña el último registro
    guardado de la zona desde la caché del histórico y se cuenta como
    ``cached``.
    """
    summary = {"saved": 0, "duplicates": 0, "cached": 0, "errors": 0}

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

    if zones is None or api_config is None:
        summary["errors"] += 1
        print_func("\nError: falta la configuración de zonas o de la API.")
        print_func(_format_summary(summary))
        return summary

    print_func("\n--- Ingesta automática ---")
    payloads_by_city: dict[str, dict[str, Any]] = {}
    failures_by_city: dict[str, WeatherAPIError] = {}

    for zone in zones:
        zone_name = str(zone.get("name", "")).strip()
        city = str(zone.get("city") or zone_name).strip()
        if not zone_name or not city:
            summary["errors"] += 1
            print_func("Error: hay una zona mal configurada en config.json.")
            continue

        try:
            if city in failures_by_city:
                raise failures_by_city[city]
            if city not in payloads_by_city:
                payloads_by_city[city] = fetch_func(city, api_config)
            record = normalize_func(payloads_by_city[city], zone_name)
            saved = save_func(json_path, record)
        except WeatherAPIError as error:
            # Sin respuesta de la API: se sigue con el histórico como
            # caché y se avisa de qué dato se está enseñando.
            failures_by_city.setdefault(city, error)
            cached = _latest_cached_record(json_path, zone_name)
            if cached is None:
                summary["errors"] += 1
                print_func(
                    f"{zone_name}: no se pudo contactar con OpenWeather "
                    f"({error}) y no hay registros guardados de esta zona."
                )
                continue
            summary["cached"] += 1
            print_func(
                f"{zone_name}: sin respuesta de OpenWeather ({error}). "
                f"Se usa como caché el último registro guardado, "
                f"del {_record_date(cached)}."
            )
            _print_alerts(cached, zone_name, print_func)
            continue
        except Exception as error:  # Una zona no debe parar a las demás.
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
    """Devuelve el resumen final de la ingesta, fácil de leer."""
    return (
        "\nResumen de la ingesta automática: "
        f"{summary['saved']} guardados, "
        f"{summary['duplicates']} duplicados, "
        f"{summary['cached']} desde caché, "
        f"{summary['errors']} errores."
    )