"""Registro seguro de peticiones HTTP en un archivo de log."""

from datetime import datetime
from pathlib import Path


DEFAULT_LOG_DIR = Path("logs")
LOG_FILE_NAME = "api.log"


def _clean(value: str) -> str:
    """Deja un valor en una sola línea para que el log sea fácil de leer."""
    return " ".join(value.split())


def log_api_request(
    zone: str,
    status: int | None,
    latency: float,
    ok: bool,
    error: str | None = None,
    log_dir: str | Path = DEFAULT_LOG_DIR,
) -> Path:
    """Añade una línea al log de peticiones y devuelve la ruta del archivo.

    Solo se registran la fecha y hora, la zona, el código HTTP, la latencia
    en milisegundos y si la petición salió bien o mal. Nunca se registra la
    clave de la API ni la URL completa.
    """
    directory = Path(log_dir)
    directory.mkdir(parents=True, exist_ok=True)
    log_path = directory / LOG_FILE_NAME

    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    status_text = str(status) if status is not None else "sin_respuesta"
    result = "OK" if ok else "ERROR"
    line = (
        f"{timestamp} | zona={_clean(zone)} | estado={status_text} | "
        f"latencia_ms={latency * 1000:.1f} | resultado={result}"
    )
    if error:
        line += f" | error={_clean(error)}"

    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(line + "\n")

    return log_path