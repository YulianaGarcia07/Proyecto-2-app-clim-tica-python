"""Cliente HTTP para consultar datos meteorológicos en OpenWeather."""

import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import requests

from climegreen.logging_config import log_api_request


REQUEST_TIMEOUT_SECONDS = 10.0
DEFAULT_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
USER_AGENT = "ClimeGreen/1.0"
# Máximo dos reintentos (tres intentos en total) ante fallos temporales,
# con pausa creciente entre intentos. Nunca se reintenta un error que no
# se arregla solo, como una clave inválida (401) o una zona inexistente.
MAX_RETRIES = 2
RETRY_DELAYS_SECONDS = (1.0, 2.0)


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


def _retry_delays(config: Mapping[str, Any]) -> tuple[float, ...]:
    """Devuelve la pausa antes de cada reintento; los tests la acortan."""
    delays = config.get("retry_delays", RETRY_DELAYS_SECONDS)
    if isinstance(delays, Sequence) and not isinstance(delays, str):
        return tuple(float(delay) for delay in delays)
    return RETRY_DELAYS_SECONDS


def _is_retryable_status(status_code: int) -> bool:
    """Devuelve True si el error HTTP es temporal y merece reintento."""
    return status_code == 429 or 500 <= status_code < 600


def fetch_weather(
    zone: str,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    """Obtiene el tiempo actual de una zona desde OpenWeather.

    Ante un timeout o un error temporal (429 o 5xx) reintenta como máximo
    dos veces, con una pausa creciente entre intentos. Cada intento se
    registra en el log. Los errores que no se arreglan solos (401, 403,
    404) y la falta de conexión no se reintentan.

    Args:
        zone: Nombre de la ciudad o zona que se quiere consultar.
        config: Configuración con ``api_key`` y, opcionalmente,
            ``base_url`` y ``retry_delays``.

    Returns:
        El JSON crudo devuelto por OpenWeather cuando responde ``200``.

    Raises:
        WeatherAPIError: Si falta configuración, se supera el timeout,
            falla la conexión o la API devuelve un error HTTP.
    """
    if not zone.strip():
        raise WeatherAPIError("La zona no puede estar vacía.")

    api_key = str(config.get("api_key") or "").strip()
    if not api_key:
        raise WeatherAPIError("Falta la clave de OpenWeather.")

    base_url = str(config.get("base_url") or DEFAULT_BASE_URL)
    log_dir = Path(str(config.get("log_dir") or "logs"))
    delays = _retry_delays(config)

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

    for attempt in range(MAX_RETRIES + 1):
        is_last_attempt = attempt == MAX_RETRIES
        start = time.perf_counter()
        try:
            response = requests.get(
                base_url,
                params=params,
                headers=headers,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.Timeout as exc:
            log_api_request(
                zone,
                None,
                time.perf_counter() - start,
                False,
                error="timeout",
                log_dir=log_dir,
            )
            if is_last_attempt:
                raise WeatherAPIError(
                    "OpenWeather tardó demasiado en responder "
                    f"tras {MAX_RETRIES + 1} intentos."
                ) from exc
            time.sleep(delays[attempt])
            continue
        except requests.RequestException as exc:
            log_api_request(
                zone,
                None,
                time.perf_counter() - start,
                False,
                error="error_de_red",
                log_dir=log_dir,
            )
            raise WeatherAPIError(
                "No se pudo conectar con OpenWeather. "
                "Comprueba tu conexión a internet."
            ) from exc

        latency = time.perf_counter() - start

        if response.status_code == 200:
            try:
                data = response.json()
            except ValueError as exc:
                log_api_request(
                    zone,
                    response.status_code,
                    latency,
                    False,
                    error="respuesta_no_valida",
                    log_dir=log_dir,
                )
                raise WeatherAPIError(
                    "OpenWeather devolvió una respuesta no válida.",
                    status_code=200,
                ) from exc

            if not isinstance(data, dict):
                log_api_request(
                    zone,
                    response.status_code,
                    latency,
                    False,
                    error="formato_inesperado",
                    log_dir=log_dir,
                )
                raise WeatherAPIError(
                    "OpenWeather devolvió un formato inesperado.",
                    status_code=200,
                )

            log_api_request(
                zone,
                response.status_code,
                latency,
                True,
                log_dir=log_dir,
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

        log_api_request(
            zone,
            response.status_code,
            latency,
            False,
            error="error_http",
            log_dir=log_dir,
        )

        if _is_retryable_status(response.status_code) and not is_last_attempt:
            time.sleep(delays[attempt])
            continue

        raise WeatherAPIError(message, status_code=response.status_code)

    # Inalcanzable: el bucle siempre devuelve o lanza. Se deja por claridad.
    raise WeatherAPIError("OpenWeather no respondió.")