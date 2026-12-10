"""Read-only sensors."""

from math import isfinite

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.util.dt import parse_datetime

from .entity import BrewtoolsEntity, setup_readings
from .readings import SENSORS

CLASSES = {
    "°C": SensorDeviceClass.TEMPERATURE,
    "bar": SensorDeviceClass.PRESSURE,
    "A": SensorDeviceClass.CURRENT,
    "L": SensorDeviceClass.VOLUME,
    "s": SensorDeviceClass.DURATION,
    "h": SensorDeviceClass.DURATION,
}
TIMESTAMPS = {"last_seen_at", "live.received_at", "system.received_at"}
ATTRIBUTE_FIELDS = {
    "batch.name": ("id", "mode", "recipe", "profile", "started_at", "ended_at"),
    "system.recipe.recipe_name": (
        "boil_time", "hopstand_time", "sanitizing_time", "cooling_target",
        "sparge_temperature", "hopstand_temperature", "strike_overshoot_temperature",
        "mash_water_amount", "sparge_water_amount", "mash_steps", "boil_steps",
        "hopstand_additions",
    ),
}


async def async_setup_entry(hass, entry, async_add_entities):
    setup_readings(entry, async_add_entities, SENSORS, BrewtoolsSensor)


class BrewtoolsSensor(BrewtoolsEntity, SensorEntity):
    def __init__(self, coordinator, system_id, reading):
        super().__init__(coordinator, system_id, reading)
        self._attr_native_unit_of_measurement = reading.unit
        self._attr_device_class = CLASSES.get(reading.unit)
        if reading.path in TIMESTAMPS:
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        if reading.unit in {"°C", "bar", "A", "rpm", "%"} or reading.path in {
            "live.density_value", "live.density_manual_entry",
        }:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        value = self.reading_value
        if self.reading.path in TIMESTAMPS:
            if isinstance(value, str):
                try:
                    parsed = parse_datetime(value)
                except (ValueError, OverflowError):
                    return None
                if parsed and parsed.tzinfo:
                    return parsed
            return None
        if self.reading.unit or self._attr_state_class is not None:
            return value if type(value) in (int, float) and isfinite(value) else None
        if type(value) is str and len(value) <= 255:
            return value
        return value if type(value) in (int, float) and isfinite(value) else None

    @property
    def extra_state_attributes(self):
        keys = ATTRIBUTE_FIELDS.get(self.reading.path)
        if self.system is None or keys is None:
            return None
        prefix = self.reading.path.rsplit(".", 1)[0]
        if self.system.value(prefix) is None:
            return None
        return {key: self.system.value(f"{prefix}.{key}") for key in keys}

