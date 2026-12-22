"""JSON persistence helpers for climate records."""

import json
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

Record = dict[str, Any]

DEFAULT_SOURCE = "manual"


def _normalise_source(record: Record) -> str:
    """Return the record source, treating legacy records as manual."""
    source = record.get("source")
    if source is None or not str(source).strip():
        return DEFAULT_SOURCE
    return str(source).strip().casefold()


def _normalise_date(value: Any) -> str:
    """Return an ISO date key for ISO and legacy day-first dates."""
    text = str(value).strip()
    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, date_format).date().isoformat()
        except ValueError:
            continue
    return text


def _record_key(record: Record) -> tuple[str, str, str]:
    """Return the identity key: date, zone and source."""
    return (
        _normalise_date(record.get("date")),
        str(record.get("zone", "")).strip().casefold(),
        _normalise_source(record),
    )


def _load_data_strict(json_path: str | Path) -> list[Record]:
    """Load records, raising instead of hiding a corrupt history file."""
    path = Path(json_path)
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list) or not all(
        isinstance(item, dict) for item in data
    ):
        raise ValueError("JSON must contain a list of objects")
    return data


def load_data(json_path: str | Path) -> list[Record]:
    """Load a list of records from JSON, returning an empty list on bad input."""
    try:
        return _load_data_strict(json_path)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Warning: could not load data: {error}")
        return []


def save_data(json_path: str | Path, data: list[Record]) -> None:
    """Save records atomically and keep a backup of the previous file."""
    path = Path(json_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as file:
            temporary = Path(file.name)
            json.dump(data, file, indent=4, ensure_ascii=False, allow_nan=False)
            file.write("\n")
        if path.exists():
            shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def add_record(data: list[Record], record: Record) -> bool:
    """Add a record unless date, zone and source already exist.

    Records without ``source`` are treated as manual, so an automatic
    record can coexist with a legacy or manual record for the same date
    and zone. Existing records are never modified or removed.
    """
    new_record = dict(record)
    new_record["source"] = _normalise_source(new_record)

    if any(_record_key(existing) == _record_key(new_record) for existing in data):
        return False

    data.append(new_record)
    return True


def save_record(json_path: str | Path, record: Record) -> bool:
    """Append one record to the JSON history without duplicating it.

    Returns ``True`` when the record was saved and ``False`` when the
    same date, zone and source already existed. A duplicate does not
    touch the file. If the existing history is corrupt, ``ValueError``
    or ``OSError`` is raised and the file is left untouched instead of
    being overwritten with only the new record.
    """
    data = _load_data_strict(json_path)
    if not add_record(data, record):
        return False
    save_data(json_path, data)
    return True


def filter_by_zone(data: list[Record], zone: str | None = None) -> list[Record]:
    """Return records for zone, or all records when zone is empty or ``All``."""
    if not zone or zone.casefold() in {"all", "todas"}:
        return list(data)
    return [record for record in data if record.get("zone") == zone]
