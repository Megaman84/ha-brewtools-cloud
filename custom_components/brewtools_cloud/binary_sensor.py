"""Connection state, alarms and other boolean telemetry."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .entity import BrewtoolsEntity, setup_readings
from .readings import BINARY_SENSORS


async def async_setup_entry(hass, entry, async_add_entities):
    setup_readings(entry, async_add_entities, BINARY_SENSORS, BrewtoolsBinarySensor)


class BrewtoolsBinarySensor(BrewtoolsEntity, BinarySensorEntity):
    def __init__(self, coordinator, system_id, reading):
        super().__init__(coordinator, system_id, reading)
        if reading.path == "online":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
        elif reading.path in ("alarms", "warnings"):
            self._attr_device_class = BinarySensorDeviceClass.PROBLEM

    def _alerts(self):
        if self.system is None or self.reading.path not in ("alarms", "warnings"):
            return None
        items = self.system.value("alarms")
        if not isinstance(items, list):
            return None
        kind = "alarm" if self.reading.path == "alarms" else "warning"
        keys = ("code", "title", "message", "source", "started_at")
        return [
            {key: item[key] for key in keys if key in item}
            for item in items if isinstance(item, dict) and item.get("type") == kind
        ]

    @property
    def is_on(self):
        if self.reading.path in ("alarms", "warnings"):
            alerts = self._alerts()
            return bool(alerts) if alerts is not None else None
        value = self.reading_value
        return value if isinstance(value, bool) else None

    @property
    def extra_state_attributes(self):
        alerts = self._alerts()
        return {"alerts": alerts} if alerts is not None else None

