"""Pruebas del cliente de OpenWeather."""

import unittest
from unittest.mock import Mock, patch

import requests

from climegreen.api_client import WeatherAPIError, fetch_weather


class FetchWeatherTests(unittest.TestCase):
    """Comprueba las respuestas correctas y los errores controlados."""

    def setUp(self) -> None:
        """Prepara una configuración de prueba sin claves reales."""
        self.config = {"api_key": "test-key"}

    @patch("climegreen.api_client.requests.get")
    def test_returns_raw_json_on_200(self, mock_get: Mock) -> None:
        """Un 200 devuelve el JSON crudo y usa los parámetros pedidos."""
        payload = {"name": "Madrid", "main": {"temp": 20.5}}
        response = Mock(status_code=200)
        response.json.return_value = payload
        mock_get.return_value = response

        result = fetch_weather("Madrid", self.config)

        self.assertEqual(result, payload)
        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["params"]["q"], "Madrid")
        self.assertEqual(kwargs["params"]["units"], "metric")
        self.assertEqual(
            kwargs["headers"]["User-Agent"],
            "ClimeGreen/1.0",
        )
        self.assertEqual(kwargs["timeout"], 10.0)

    @patch("climegreen.api_client.requests.get")
    def test_http_errors_raise_weather_api_error(
        self,
        mock_get: Mock,
    ) -> None:
        """Los errores HTTP se convierten en WeatherAPIError."""
        for status_code in (401, 403, 404, 429, 500, 503):
            with self.subTest(status_code=status_code):
                mock_get.return_value = Mock(status_code=status_code)

                with self.assertRaises(WeatherAPIError) as context:
                    fetch_weather("Madrid", self.config)

                self.assertEqual(
                    context.exception.status_code,
                    status_code,
                )

    @patch(
        "climegreen.api_client.requests.get",
        side_effect=requests.Timeout,
    )
    def test_timeout_raises_weather_api_error(
        self,
        _mock_get: Mock,
    ) -> None:
        """Un timeout se convierte en WeatherAPIError."""
        with self.assertRaises(WeatherAPIError):
            fetch_weather("Madrid", self.config)

    @patch(
        "climegreen.api_client.requests.get",
        side_effect=requests.ConnectionError,
    )
    def test_network_error_raises_weather_api_error(
        self,
        _mock_get: Mock,
    ) -> None:
        """Un error de red se convierte en WeatherAPIError."""
        with self.assertRaises(WeatherAPIError):
            fetch_weather("Madrid", self.config)


if __name__ == "__main__":
    unittest.main()
