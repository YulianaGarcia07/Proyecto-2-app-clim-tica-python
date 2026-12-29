"""Tests for the interactive record registration in the CLI."""

import json

import pytest

from climegreen import cli

VALID_ANSWERS = ["01/01/2025", "2", "20", "50", "10", "0", "2"]


@pytest.fixture
def json_path(tmp_path, monkeypatch):
    path = tmp_path / "datos.json"
    monkeypatch.setattr(cli, "JSON_PATH", path)
    return path


def feed_input(monkeypatch, answers):
    """Replace ``input`` so it returns the given answers in order."""
    iterator = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(iterator))


def test_invalid_field_is_requested_again_keeping_valid_data(
    monkeypatch, json_path, capsys
):
    feed_input(
        monkeypatch,
        ["01/01/2025", "2", "99", "abc", "20", "50", "10", "0", "2"],
    )

    assert cli.register_record() is True

    output = capsys.readouterr().out
    assert output.count("Temperatura no válida") == 2
    assert "entre -20 y 50 °C" in output
    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved == [
        {
            "date": "01/01/2025",
            "zone": "Norte",
            "temperature": 20.0,
            "humidity": 50.0,
            "wind": 10.0,
            "rain": 0.0,
            "source": "manual",
        }
    ]


@pytest.mark.parametrize(
    ("answers", "expected_message"),
    [
        (["2025-01-01", *VALID_ANSWERS], "Usa el formato DD/MM/YYYY"),
        (
            [VALID_ANSWERS[0], "Marte", *VALID_ANSWERS[1:]],
            "introduce el número de la zona",
        ),
        ([*VALID_ANSWERS[:3], "120", *VALID_ANSWERS[3:]], "entre 0 y 100 %"),
        ([*VALID_ANSWERS[:4], "-5", *VALID_ANSWERS[4:]], "entre 0 y 150 km/h"),
        ([*VALID_ANSWERS[:5], "-1", *VALID_ANSWERS[5:]], "mayor o igual a 0 mm"),
    ],
)
def test_error_message_names_field_and_accepted_format(
    monkeypatch, json_path, capsys, answers, expected_message
):
    feed_input(monkeypatch, answers)

    assert cli.register_record() is True
    assert expected_message in capsys.readouterr().out


def test_number_accepts_comma_as_decimal_separator(monkeypatch, json_path):
    feed_input(monkeypatch, ["01/01/2025", "2", "20,5", "50", "10", "0", "2"])

    assert cli.register_record() is True
    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved[0]["temperature"] == 20.5


def test_success_message_not_shown_when_save_fails(monkeypatch, json_path, capsys):
    def failing_save(*_args):
        raise OSError("disco lleno")

    monkeypatch.setattr(cli, "save_data", failing_save)
    feed_input(monkeypatch, VALID_ANSWERS)

    assert cli.register_record() is False
    output = capsys.readouterr().out
    assert "guardado correctamente" not in output
    assert "no se pudo guardar" in output


def test_success_message_not_shown_for_duplicate(monkeypatch, json_path, capsys):
    feed_input(monkeypatch, VALID_ANSWERS * 2)
    assert cli.register_record() is True
    capsys.readouterr()

    assert cli.register_record() is False
    output = capsys.readouterr().out
    assert "guardado correctamente" not in output
    assert "Ya existe un registro" in output


def test_menu_option_3_runs_automatic_ingestion(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(
        cli, "run_automatic_ingestion", lambda: calls.append(True)
    )
    feed_input(monkeypatch, ["3", "4"])

    cli.run_console()

    assert calls == [True]
    output = capsys.readouterr().out
    assert "3) Ingesta automática" in output
    assert "4) Salir" in output
