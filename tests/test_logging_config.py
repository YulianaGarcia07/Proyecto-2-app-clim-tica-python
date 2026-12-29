"""Pruebas del registro de peticiones HTTP."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from climegreen.api_client import WeatherAPIError, fetch_weather
from climegreen.logging_config import log_api_request


class LoggingConfigTests(unittest.TestCase):
    """Comprueba que las peticiones buenas y malas dejan log seguro."""

    def test_log_api_request_writes_one_line(self) -> None:
        """Una petición correcta guarda zona, estado, latencia y OK."""
        with tempfile.TemporaryDirectory() as tmp:
            log_path = log_api_request(
                "Madrid",
                200,
                0.123,
                True,
                log_dir=Path(tmp),
            )
            content = log_path.read_text(encoding="utf-8")

        self.assertIn("zona=Madrid", content)
        self.assertIn("estado=200", content)
        self.assertIn("latencia_ms=123.0", content)
        self.assertIn("resultado=OK", content)

    @patch("climegreen.api_client.requests.get")
    def test_successful_request_leaves_log_without_key(
        self, mock_get: Mock
    ) -> None:
        """Una respuesta 200 deja log y nunca escribe la clave."""
        response = Mock(status_code=200)
        response.json.return_value = {"name": "Madrid"}
        mock_get.return_value = response

        with tempfile.TemporaryDirectory() as tmp:
            result = fetch_weather(
                "Madrid",
                {"api_key": "clave-secreta", "log_dir": tmp, "retry_delays": (0.0, 0.0)},
            )
            content = (Path(tmp) / "api.log").read_text(encoding="utf-8")

        self.assertEqual(result, {"name": "Madrid"})
        self.assertIn("estado=200", content)
        self.assertIn("resultado=OK", content)
        self.assertNotIn("clave-secreta", content)
        self.assertNotIn("appid", content)

    @patch("climegreen.api_client.requests.get")
    def test_http_error_leaves_log(self, mock_get: Mock) -> None:
        """Un error HTTP también deja log antes de lanzar la excepción."""
        mock_get.return_value = Mock(status_code=429)

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(WeatherAPIError):
                fetch_weather(
                    "Madrid",
                    {"api_key": "clave-secreta", "log_dir": tmp, "retry_delays": (0.0, 0.0)},
                )
            content = (Path(tmp) / "api.log").read_text(encoding="utf-8")

        self.assertIn("estado=429", content)
        self.assertIn("resultado=ERROR", content)
        self.assertNotIn("clave-secreta", content)

    @patch(
        "climegreen.api_client.requests.get",
        side_effect=requests.Timeout,
    )
    def test_timeout_leaves_log_without_status(
        self, _mock_get: Mock
    ) -> None:
        """Un timeout deja log sin código HTTP."""
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(WeatherAPIError):
                fetch_weather(
                    "Madrid",
                    {"api_key": "clave-secreta", "log_dir": tmp, "retry_delays": (0.0, 0.0)},
                )
            content = (Path(tmp) / "api.log").read_text(encoding="utf-8")

        self.assertIn("estado=sin_respuesta", content)
        self.assertIn("error=timeout", content)
        self.assertNotIn("clave-secreta", content)


if __name__ == "__main__":
    unittest.main()