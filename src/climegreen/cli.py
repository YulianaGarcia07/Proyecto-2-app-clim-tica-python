"""Interactive command-line interface for ClimeGreen."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from .alerts import evaluate_record, format_alert_block
from .config import JSON_PATH, VALID_ZONES
from .ingestion import run_automatic_ingestion
from .storage import add_record, filter_by_zone, load_data, save_data
from .validations import (
    validate_date,
    validate_humidity,
    validate_rain,
    validate_temperature,
    validate_wind,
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


def select_zone(zones: Iterable[str] = VALID_ZONES) -> str:
    """Display available zones as a numbered list and return the chosen zone."""
    zone_list = list(zones)
    if not zone_list:
        raise ValueError("No hay zonas configuradas disponibles.")

    print("\nZonas disponibles:")
    for index, zone_name in enumerate(zone_list, start=1):
        print(f"{index}) {zone_name}")

    while True:
        raw_choice = input(
            f"Selecciona una zona (1-{len(zone_list)}): "
        ).strip()
        try:
            choice = int(raw_choice)
        except ValueError:
            print("Error: introduce el número de la zona.")
            continue

        if 1 <= choice <= len(zone_list):
            return zone_list[choice - 1]

        print(f"Error: selecciona un número entre 1 y {len(zone_list)}.")


def register_record() -> bool:
    """Collect, validate, and persist climate records.

    Each field is validated as soon as it is entered and only the invalid
    field is requested again. The zone is selected from a numbered list.
    After each attempt, the user can register another record or return to
    the main menu. Returns ``True`` only when the last record was saved.
    """
    while True:
        print("\n--- Nuevo registro de medición ---")
        record = {
            "date": request_field(
                "Fecha (DD/MM/YYYY): ",
                "Fecha no válida. Usa el formato DD/MM/YYYY "
                "(ej. 05/03/2025) y una fecha que no sea futura.",
                validate_date,
            ),
            "zone": select_zone(VALID_ZONES),
            "temperature": request_field(
                "Temperatura (°C): ",
                "Temperatura no válida. Introduce un número "
                "entre -20 y 50 °C.",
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
                "Viento no válido. Introduce un número "
                "entre 0 y 150 km/h.",
                validate_wind,
                parse_number,
            ),
            "rain": request_field(
                "Lluvia (mm): ",
                "Lluvia no válida. Introduce un número "
                "mayor o igual a 0 mm.",
                validate_rain,
                parse_number,
            ),
        }

        data = load_data(JSON_PATH)
        if not add_record(data, record):
            print(
                "Ya existe un registro para esa fecha y zona. "
                "No se ha guardado."
            )
            saved = False
        else:
            try:
                save_data(JSON_PATH, data)
            except (OSError, TypeError, ValueError) as error:
                print(f"\nError: no se pudo guardar la medición ({error}).")
                saved = False
            else:
                print("\nRegistro guardado correctamente.")
                print(
                    format_alert_block(
                        evaluate_record(record), zone=record["zone"]
                    )
                )
                saved = True

        while True:
            print("\n----------------------------------")
            print("¿Qué deseas hacer a continuación?")
            print("1) Registrar otra medición")
            print("2) Volver al menú principal")
            sub_option = input("Selecciona una opción (1-2): ").strip()
            if sub_option == "1":
                break
            if sub_option == "2":
                return saved
            print(
                "Error: Introduce 1 para registrar otra medición "
                "o 2 para volver al menú."
            )


def show_records() -> None:
    """Display records filtered by zone."""
    zone = input("Zona (deja vacío para consultar todas): ").strip()
    if zone and zone.casefold() not in {
        item.casefold() for item in VALID_ZONES
    }:
        print(
            "Zona desconocida. Elige una de estas: "
            f"{', '.join(VALID_ZONES)}."
        )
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
        print("3) Ingesta automática")
        print("4) Salir")
        try:
            option = input("Selecciona una opción (1-4): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nHasta pronto.")
            return
        if option == "1":
            register_record()
        elif option == "2":
            show_records()
        elif option == "3":
            run_automatic_ingestion()
        elif option == "4":
            print("Hasta pronto.")
            return
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    run_console()