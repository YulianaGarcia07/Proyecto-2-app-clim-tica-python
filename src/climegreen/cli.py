"""Interactive command-line interface for ClimeGreen."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .alerts import evaluate_record, format_alert_block
from .config import JSON_PATH, VALID_ZONES
from .storage import add_record, filter_by_zone, load_data, save_data
from .validations import (
    validate_date,
    validate_humidity,
    validate_rain,
    validate_temperature,
    validate_wind,
    validate_zone,
)


def request_field(
    prompt: str,
    error_message: str,
    validator: Callable[[Any], bool],
    parser: Callable[[str], Any] = str.strip,
) -> Any:
    """Ask for one field until it is valid and return the parsed value."""
    while True:
        raw = input(prompt).strip()
        try:
            value = parser(raw)
        except ValueError:
            value = None
        if value is not None and validator(value):
            return value
        print(f"Error: {error_message}")


def parse_number(raw: str) -> float:
    """Convert text to float, accepting comma or dot as decimal separator."""
    return float(raw.replace(",", "."))


def register_record() -> bool:
    """Collect, validate, and persist one climate record.

    Each field is validated as soon as it is entered and only the invalid
    field is requested again. Returns ``True`` only when the record has been
    saved, so the success message never appears otherwise.
    """
    record = {
        "date": request_field(
            "Fecha (DD/MM/YYYY): ",
            "Fecha no válida. Usa el formato DD/MM/YYYY (ej. 05/03/2025) "
            "y una fecha que no sea futura.",
            validate_date,
        ),
        "zone": request_field(
            "Zona: ",
            f"Zona no válida. Elige una de estas: {', '.join(VALID_ZONES)}.",
            lambda zone: validate_zone(zone, VALID_ZONES),
        ),
        "temperature": request_field(
            "Temperatura (°C): ",
            "Temperatura no válida. Introduce un número entre -20 y 50 °C.",
            validate_temperature,
            parse_number,
        ),
        "humidity": request_field(
            "Humedad (%): ",
            "Humedad no válida. Introduce un número entre 0 y 100 %.",
            validate_humidity,
            parse_number,
        ),
        "wind": request_field(
            "Viento (km/h): ",
            "Viento no válido. Introduce un número entre 0 y 150 km/h.",
            validate_wind,
            parse_number,
        ),
        "rain": request_field(
            "Lluvia (mm): ",
            "Lluvia no válida. Introduce un número mayor o igual a 0 mm.",
            validate_rain,
            parse_number,
        ),
    }

    data = load_data(JSON_PATH)
    if not add_record(data, record):
        print("Ya existe un registro para esa fecha y zona. No se ha guardado.")
        return False
    try:
        save_data(JSON_PATH, data)
    except (OSError, TypeError, ValueError) as error:
        print(f"\nError: no se pudo guardar la medición ({error}).")
        return False
    print("\nRegistro guardado correctamente.")
    print(format_alert_block(evaluate_record(record), zone=record["zone"]))
    return True


def show_records() -> None:
    """Display records filtered by zone."""
    zone = input("Zona (deja vacío para consultar todas): ").strip()
    if zone and zone.casefold() not in {item.casefold() for item in VALID_ZONES}:
        print(f"Zona desconocida. Elige una de estas: {', '.join(VALID_ZONES)}.")
        return
    records = filter_by_zone(load_data(JSON_PATH), zone or None)
    if not records:
        print("No se encontraron registros.")
        return
    for record in records:
        alerts = evaluate_record(record)
        status = " | ".join(alerts) if alerts else "Normal"
        print(
            f"{record['date']} | {record['zone']} | "
            f"{record['temperature']} °C | {status}"
        )


def run_console() -> None:
    """Run the interactive console menu."""
    while True:
        print("\n=== CLIMEGREEN ===")
        print("1) Registrar medición")
        print("2) Consultar por zona")
        print("3) Salir")
        try:
            option = input("Selecciona una opción (1-3): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nHasta pronto.")
            return
        if option == "1":
            register_record()
        elif option == "2":
            show_records()
        elif option == "3":
            print("Hasta pronto.")
            return
        else:
            print("Opción no válida.")
