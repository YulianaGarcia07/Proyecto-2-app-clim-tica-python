"""Unit tests for JSON persistence."""

import json

import pytest

from climegreen.storage import (
    add_record,
    filter_by_zone,
    load_data,
    save_data,
    save_record,
)

RECORD_CENTRE = {
    "date": "2025-01-01",
    "zone": "Centro",
    "temperature": 15.0,
    "humidity": 65.0,
    "wind": 12.0,
    "rain": 0.0,
}
RECORD_NORTH = {
    "date": "2025-01-01",
    "zone": "Norte",
    "temperature": 12.0,
    "humidity": 70.0,
    "wind": 18.0,
    "rain": 2.0,
}
RECORD_AUTOMATIC = {
    **RECORD_CENTRE,
    "temperature": 16.5,
    "source": "openweather",
}


def test_load_data(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps([RECORD_CENTRE]), encoding="utf-8")
    assert load_data(path) == [RECORD_CENTRE]


def test_load_missing_file(tmp_path):
    assert load_data(tmp_path / "missing.json") == []


def test_load_corrupt_json(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("invalid JSON", encoding="utf-8")
    assert load_data(path) == []


def test_save_preserves_existing_records(tmp_path):
    path = tmp_path / "data.json"
    save_data(path, [RECORD_CENTRE])
    data = load_data(path)
    assert add_record(data, RECORD_NORTH)
    save_data(path, data)
    assert load_data(path) == [
        RECORD_CENTRE,
        {**RECORD_NORTH, "source": "manual"},
    ]


def test_backup_is_created(tmp_path):
    path = tmp_path / "data.json"
    save_data(path, [RECORD_CENTRE])
    save_data(path, [RECORD_CENTRE, RECORD_NORTH])
    assert load_data(tmp_path / "data.json.bak") == [RECORD_CENTRE]


def test_duplicate_is_rejected():
    data = [RECORD_CENTRE.copy()]
    duplicate = RECORD_CENTRE.copy()
    duplicate["temperature"] = 20.0
    assert add_record(data, duplicate) is False
    assert data == [RECORD_CENTRE]


def test_same_date_different_zone_is_allowed():
    data = [RECORD_CENTRE.copy()]
    assert add_record(data, RECORD_NORTH.copy()) is True
    assert len(data) == 2


def test_manual_and_automatic_records_coexist():
    data = [RECORD_CENTRE.copy()]

    assert add_record(data, RECORD_AUTOMATIC.copy()) is True
    assert data == [RECORD_CENTRE, RECORD_AUTOMATIC]


def test_automatic_duplicate_is_rejected():
    data = [RECORD_AUTOMATIC.copy()]
    duplicate = {**RECORD_AUTOMATIC, "temperature": 20.0}

    assert add_record(data, duplicate) is False
    assert data == [RECORD_AUTOMATIC]


def test_legacy_date_format_is_the_same_day_for_duplicates():
    data = [{**RECORD_CENTRE, "date": "01/01/2025"}]

    assert add_record(data, RECORD_CENTRE.copy()) is False
    assert add_record(data, RECORD_AUTOMATIC.copy()) is True


def test_save_record_twice_does_not_duplicate_or_touch_file(tmp_path):
    path = tmp_path / "data.json"
    save_data(path, [RECORD_CENTRE])
    original = path.read_text(encoding="utf-8")

    assert save_record(path, RECORD_AUTOMATIC) is True
    saved_once = path.read_text(encoding="utf-8")
    assert save_record(path, RECORD_AUTOMATIC) is False

    assert path.read_text(encoding="utf-8") == saved_once
    assert load_data(path) == [RECORD_CENTRE, RECORD_AUTOMATIC]
    assert load_data(tmp_path / "data.json.bak") == [RECORD_CENTRE]
    assert original != saved_once


def test_save_record_preserves_history_and_backup(tmp_path):
    path = tmp_path / "data.json"
    history = [RECORD_CENTRE, RECORD_NORTH]
    save_data(path, history)

    assert save_record(path, RECORD_AUTOMATIC) is True

    assert load_data(path) == [*history, RECORD_AUTOMATIC]
    assert load_data(tmp_path / "data.json.bak") == history


def test_save_record_does_not_overwrite_corrupt_history(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("invalid JSON", encoding="utf-8")

    with pytest.raises(ValueError):
        save_record(path, RECORD_AUTOMATIC)

    assert path.read_text(encoding="utf-8") == "invalid JSON"
    assert not (tmp_path / "data.json.bak").exists()


def test_filter_by_zone_does_not_mutate_input():
    data = [RECORD_CENTRE, RECORD_NORTH]
    assert filter_by_zone(data, "Centro") == [RECORD_CENTRE]
    assert filter_by_zone(data, "Norte") == [RECORD_NORTH]
    assert filter_by_zone(data, "Sur") == []
    assert filter_by_zone(data) == data
    assert len(data) == 2
