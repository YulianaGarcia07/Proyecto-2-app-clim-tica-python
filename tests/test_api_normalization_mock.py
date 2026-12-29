"""Pruebas sin internet del cliente API junto con la normalización."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from climegreen.api_client import fetch_weather
from climegreen.normalization import normalize_weather


FIXTURE_PATH = (
    Path(__file__).parent / "fixtures" / "openweather_ejemplo.json"
)


def load_fixture() -> dict:
    """Carga la respuesta de ejemplo guardada, sin secretos."""
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


class ApiNormalizationMockTests(unittest.TestCase):
    """Comprueba el flujo respuesta 200 -> dato normalizado con mock."""

    def test_fixture_has_no_secrets(self) -> None:
        """La fixture no contiene clave ni parámetros de autenticación."""
        content = FIXTURE_PATH.read_text(encoding="utf-8").lower()

        self.assertNotIn("appid", content)
        self.assertNotIn("api_key", content)
        self.assertNotIn("openweather_api_key", content)
        self.assertEqual(load_fixture()["cod"], 200)

    @patch("climegreen.api_client.requests.get")
    def test_mocked_200_response_normalizes_fixture(
        self,
        mock_get: Mock,
    ) -> None:
        """Una respuesta 200 simulada se normaliza sin usar internet."""
        payload = load_fixture()
        response = Mock(status_code=200)
        response.json.return_value = payload
        mock_get.return_value = response

        with tempfile.TemporaryDirectory() as tmp:
            fetched = fetch_weather(
                "Madrid",
                {"api_key": "clave-falsa", "log_dir": tmp},
            )

        record = normalize_weather(fetched, "Centro")

        self.assertEqual(fetched, payload)
        self.assertEqual(
            record,
            {
                "date": "2026-12-18",
                "zone": "Centro",
                "temperature": 9.39,
                "humidity": 91.0,
                "wind": 25.92,
                "rain": None,
                "source": "openweather",
            },
        )
        mock_get.assert_called_once()
        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["params"]["q"], "Madrid")
        self.assertEqual(kwargs["params"]["appid"], "clave-falsa")
        self.assertEqual(kwargs["params"]["units"], "metric")
        self.assertEqual(kwargs["params"]["lang"], "es")
        self.assertEqual(kwargs["timeout"], 10.0)

    @patch("climegreen.api_client.requests.get")
    def test_mocked_response_converts_wind_to_kmh(
        self,
        mock_get: Mock,
    ) -> None:
        """El viento de la fixture pasa de 7.2 m/s a 25.92 km/h."""
        payload = load_fixture()
        response = Mock(status_code=200)
        response.json.return_value = payload
        mock_get.return_value = response

        with tempfile.TemporaryDirectory() as tmp:
            fetched = fetch_weather(
                "Madrid",
                {"api_key": "clave-falsa", "log_dir": tmp},
            )

        self.assertEqual(payload["wind"]["speed"], 7.2)
        self.assertEqual(
            normalize_weather(fetched, "Centro")["wind"],
            25.92,
        )


if __name__ == "__main__":
    unittest.main()