"""Brewtools numeric controls."""

from homeassistant.components.number import NumberEntity, NumberMode

from .control_entity import BrewtoolsControl, setup_controls
from .control_rules import bounds, numeric


async def async_setup_entry(hass, entry, async_add_entities):
    setup_controls(entry, async_add_entities, "number", BrewtoolsNumber)


class BrewtoolsNumber(BrewtoolsControl, NumberEntity):
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, system, setting, limits):
        super().__init__(coordinator, system, setting, limits)
        self._attr_native_min_value, self._attr_native_max_value = bounds(setting, limits)
        self._attr_native_step = setting.step
        self._attr_native_unit_of_measurement = setting.unit

    @property
    def native_value(self):
        value = self.reading_value
        return value if numeric(value) else None

    async def async_set_native_value(self, value):
        await self.async_request(value)

