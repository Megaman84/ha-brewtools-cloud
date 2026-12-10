"""Calculate conservative, measured fermentation indicators."""

from datetime import datetime, timedelta, timezone
from math import isfinite


def sg(value):
    return value if type(value) in (float, int) and isfinite(value) and 0.9 <= value <= 1.2 else None


def plato(value):
    return ((135.997 * value - 630.272) * value + 1111.14) * value - 616.868


def numeric(value):
    return type(value) in (float, int) and isfinite(value)


def difference(measured, setpoint):
    return round(measured - setpoint, 3) if numeric(measured) and numeric(setpoint) else None


def reading_time(value):
    try:
        time = datetime.fromisoformat(value)
        return time if time.tzinfo is not None else None
    except (ValueError, TypeError):
        return None


def summarize(run, system, original_gravity=None, now=None):
    """Use actual timestamps, require coverage, and never infer original gravity."""
    now = now or datetime.now(timezone.utc)
    recorded = run.get("series", {}).get("density_value", [])
    measurements = {}
    for value, density in recorded:
        time = reading_time(value)
        if time is not None and time <= now and sg(density) is not None:
            measurements[time] = density
    values = sorted(measurements.items())
    started = reading_time(run.get("started_at"))
    online = system.value("online") is True
    current = sg(system.value("live.density_value")) if online else None
    original = sg(original_gravity)
    result = {
        "gravity_plato": round(plato(current), 2) if current is not None else None,
        "duration_hours": round((now - started).total_seconds() / 3600, 1)
        if started and started <= now else None,
        "temperature_delta_c": difference(
            system.value("live.temperature_selected_sensor_value"), system.value("live.temperature_setpoint"),
        ) if online else None,
        "pressure_delta_bar": difference(system.value("live.pressure"), system.value("live.pressure_setpoint")) if online else None,
        "change_24h_plato": None, "change_48h_plato": None, "stable_24h": None,
        "original_gravity_sg": original,
        "attenuation_percent": None, "estimated_abv_percent": None,
        "samples": len(values),
    }

    if current is not None and original is not None and 1 < original <= 1.2 and 0.98 <= current <= original:
        result["attenuation_percent"] = round(100 * (original - current) / (original - 1), 1)
        result["estimated_abv_percent"] = round(131.25 * (original - current), 2)

    # Brewtools commonly updates density hourly. Stale history cannot establish stability.
    if not values or now - values[-1][0] > timedelta(hours=2):
        return result

    latest, density = values[-1]
    interval = run.get("interval_seconds")
    tolerance = timedelta(seconds=min(7200, max(3600, interval if numeric(interval) else 0)))
    for hours in (24, 48):
        start = latest - timedelta(hours=hours)
        prior = min(values, key=lambda point: abs(point[0] - start))
        if abs(prior[0] - start) > tolerance:
            continue
        result[f"change_{hours}h_plato"] = round(plato(density) - plato(prior[1]), 2)
        if hours == 24:
            window = [prior, *(point for point in values if point[0] > prior[0])]
            if len(window) >= 4 and all(b[0]-a[0] <= timedelta(hours=3) for a,b in zip(window, window[1:])):
                densities = [measurement for _, measurement in window]
                result["stable_24h"] = max(densities) - min(densities) <= 0.001000001
    return result

