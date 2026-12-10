"""Bounded, field-filtered response models for Brewtools batch endpoints."""

from math import isfinite

from .api import ApiError

BATCH_FIELDS = (
    "id", "name", "brewer", "style", "recipe", "brew_date", "completed_at",
    "abv", "volume", "original_gravity", "final_gravity",
)
RUN_FIELDS = ("id", "name", "type", "mode", "started_at", "ended_at")
NOTE_FIELDS = ("id", "text", "author", "created_at")


def _project(record, keys):
    if not isinstance(record, dict):
        raise ApiError()
    return {key: record[key] for key in keys if key in record}


def _rows(response):
    rows = response.get("data")
    if not isinstance(rows, list):
        raise ApiError()
    return rows


def archive_page(response, page):
    batches = [_project(row, BATCH_FIELDS) for row in _rows(response)]
    meta = response.get("meta")
    total = meta.get("total") if isinstance(meta, dict) else None
    links = response.get("links")
    has_next = bool(links.get("next")) if isinstance(links, dict) and "next" in links else (
        page * 50 < total if type(total) is int else len(batches) == 50
    )
    return {"batches": batches, "page": page, "has_next": has_next, "total": total}


def batch_details(response):
    raw = response.get("data")
    details = _project(raw, BATCH_FIELDS)
    details["runs"] = [_project(row, RUN_FIELDS) for row in raw.get("runs") or []]
    return {"batch": details}


def notes_list(response):
    return [_project(row, NOTE_FIELDS) for row in _rows(response)]



HISTORY_FIELDS = RUN_FIELDS + ("run_id", "system_id", "interval_seconds")
HISTORY_SERIES = frozenset({
    "temperature_selected_sensor_value", "temperature_setpoint", "pressure",
    "pressure_setpoint", "density_value", "density_manual_entry", "calculated_tank_volume",
    "temperature_tank", "temperature_target", "temperature_mash", "temperature_return",
    "temperature_hlt", "temperature_pump", "pump_percentage", "heater_percentage",
})


def batch_history(response, *, active):
    """Normalize active single-run and archived multi-run history."""
    raw = response.get("data")
    if active:
        raw = [raw]
    if not isinstance(raw, list):
        raise ApiError()
    runs = []
    for row in raw:
        run = _project(row, HISTORY_FIELDS)
        series = row.get("series")
        if not isinstance(series, dict):
            raise ApiError()
        run["series"] = {
            key: [
                [point[0], point[1]]
                for point in points
                if isinstance(point, list) and len(point) == 2 and isinstance(point[0], str)
                and type(point[1]) in (int, float) and isfinite(point[1])
            ]
            for key, points in series.items()
            if key in HISTORY_SERIES and isinstance(points, list)
        }
        runs.append(run)
    return {"runs": runs}
