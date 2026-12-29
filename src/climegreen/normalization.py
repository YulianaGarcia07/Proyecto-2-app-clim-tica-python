"""Normalización de respuestas de OpenWeatherMap al esquema interno."""

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

from climegreen.config import VALID_ZONES

SOURCE = "openweather"
# OpenWeatherMap entrega el viento en m/s y el esquema interno usa km/h.
MS_TO_KMH = 3.6


class NormalizationError(ValueError):
    """Error claro cuando la respuesta de la API no se puede normalizar."""


def _required_number(
    container: Mapping[str, Any],
    field: str,
    path: str,
) -> float:
    """Devuelve un campo numérico requerido como flotante o genera un error claro."""
    if field not in container or container[field] is None:
        raise NormalizationError(
            f"Falta el campo obligatorio '{path}' en la respuesta de la API."
        )
    value = container[field]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise NormalizationError(
            f"El campo '{path}' debe ser numérico y llegó: {value!r}."
        )
    return float(value)


def _required_block(payload: Mapping[str, Any], field: str) -> Mapping[str, Any]:
    """Devuelve un bloque de objeto requerido o genera un error claro."""
    block = payload.get(field)
    if not isinstance(block, Mapping):
        raise NormalizationError(
            f"Falta el campo obligatorio '{field}' en la respuesta de la API."
        )
    return block


def _local_date(payload: Mapping[str, Any]) -> str:
    """Devuelve la fecha ISO en la zona horaria de la ubicación reportada por la API."""
    timestamp = _required_number(payload, "dt", "dt")
    offset_seconds = payload.get("timezone", 0)
    if isinstance(offset_seconds, bool) or not isinstance(
        offset_seconds, (int, float)
    ):
        raise NormalizationError(
            "El campo 'timezone' debe ser numérico y llegó: "
            f"{offset_seconds!r}."
        )
    # ``dt`` viene en segundos Unix UTC y ``timezone`` es el desplazamiento
    # local en segundos; sumarlo da la fecha local (Europe/Madrid para
    # nuestras zonas) sin depender de la zona horaria del ordenador.
    local_moment = datetime.fromtimestamp(
        timestamp + float(offset_seconds), tz=timezone.utc
    )
    return local_moment.date().isoformat()


def _rain(payload: Mapping[str, Any]) -> float | None:
    """Devuelve lluvia en mm, o Ninguna cuando la API no lo informa."""
    rain = payload.get("rain")
    if rain is None:
        # Sin bloque de lluvia no hay dato: nunca inventar un cero.
        return None
    if not isinstance(rain, Mapping):
        raise NormalizationError(
            f"El campo 'rain' debe ser un objeto y llegó: {rain!r}."
        )
    for field in ("1h", "3h"):
        if field in rain and rain[field] is not None:
            return _required_number(rain, field, f"rain.{field}")
    return None


def normalize_weather(
    payload: Mapping[str, Any],
    zone_name: str,
) -> dict[str, Any]:
    """Convierta una carga útil de OpenWeatherMap al esquema de registro interno.

    Args:
        payload: JSON crudo devuelto por OpenWeatherMap.
        zone_name: Zona del proyecto a la que pertenece la medición.

    Returns:
        Registro con ``date``, ``zone``, ``temperature``, ``humidity``,
        ``wind``, ``rain`` y ``source`` en las unidades del esquema interno.

    Raises:
        NormalizationError: Si falta un campo obligatorio o un valor no
            tiene el tipo esperado.
    """
    if not isinstance(payload, Mapping):
        raise NormalizationError(
            f"La respuesta de la API debe ser un objeto y llegó: {payload!r}."
        )
    if zone_name not in VALID_ZONES:
        raise NormalizationError(
            f"Zona no válida: {zone_name!r}. Zonas válidas: {VALID_ZONES}."
        )

    main = _required_block(payload, "main")
    wind = _required_block(payload, "wind")

    return {
        "date": _local_date(payload),
        "zone": zone_name,
        "temperature": _required_number(main, "temp", "main.temp"),
        "humidity": _required_number(main, "humidity", "main.humidity"),
        # Conversión de unidades: m/s (API) a km/h (esquema interno).
        "wind": round(
            _required_number(wind, "speed", "wind.speed") * MS_TO_KMH, 2
        ),
        "rain": _rain(payload),
        "source": SOURCE,
    }