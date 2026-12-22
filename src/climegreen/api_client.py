"""Cliente HTTP para consultar datos meteorológicos en OpenWeather."""

from collections.abc import Mapping
from typing import Any

import requests


REQUEST_TIMEOUT_SECONDS = 10.0
DEFAULT_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
USER_AGENT = "ClimeGreen/1.0"


class WeatherAPIError(Exception):
    """Error controlado al consultar la API meteorológica."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
    ) -> None:
        """Inicializa el error con un mensaje y un código HTTP opcional."""
        super().__init__(message)
        self.status_code = status_code


def fetch_weather(
    zone: str,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    """Obtiene el tiempo actual de una zona desde OpenWeather.

    Args:
        zone: Nombre de la ciudad o zona que se quiere consultar.
        config: Configuración con ``api_key`` y, opcionalmente,
            ``base_url``.

    Returns:
        El JSON crudo devuelto por OpenWeather cuando responde ``200``.

    Raises:
        WeatherAPIError: Si falta configuración, se supera el timeout,
            falla la conexión o la API devuelve un error HTTP.
    """
    if not zone.strip():
        raise WeatherAPIError("La zona no puede estar vacía.")

    api_key = config.get("api_key")
    if not api_key:
        raise WeatherAPIError("Falta la clave de OpenWeather.")

    base_url = str(config.get("base_url") or DEFAULT_BASE_URL)

    params = {
        "q": zone,
        "appid": api_key,
        "units": "metric",
        "lang": "es",
    }
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }

    try:
        response = requests.get(
            base_url,
            params=params,
            headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.Timeout as exc:
        raise WeatherAPIError(
            "OpenWeather tardó demasiado en responder."
        ) from exc
    except requests.RequestException as exc:
        raise WeatherAPIError(
            "No se pudo conectar con OpenWeather."
        ) from exc

    if response.status_code == 200:
        try:
            data = response.json()
        except ValueError as exc:
            raise WeatherAPIError(
                "OpenWeather devolvió una respuesta no válida.",
                status_code=200,
            ) from exc

        if not isinstance(data, dict):
            raise WeatherAPIError(
                "OpenWeather devolvió un formato inesperado.",
                status_code=200,
            )

        return data

    messages = {
        401: "La clave de OpenWeather no es válida.",
        403: "OpenWeather ha denegado el acceso.",
        404: "No se ha encontrado la zona solicitada.",
        429: "Se ha superado el límite de peticiones a OpenWeather.",
    }

    if response.status_code in messages:
        message = messages[response.status_code]
    elif 500 <= response.status_code < 600:
        message = "OpenWeather tiene un error interno."
    else:
        message = "OpenWeather devolvió un error inesperado."

    raise WeatherAPIError(message, status_code=response.status_code)
