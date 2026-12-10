"""Brewtools boolean controls."""

from homeassistant.components.switch import SwitchEntity

from .control_entity import BrewtoolsControl, setup_controls


async def async_setup_entry(hass, entry, async_add_entities):
    setup_controls(entry, async_add_entities, "switch", BrewtoolsSwitch)


class BrewtoolsSwitch(BrewtoolsControl, SwitchEntity):
    @property
    def is_on(self):
        value = self.reading_value
        return value if type(value) is bool else None

    async def async_turn_on(self, **kwargs):
        await self.async_request(True)

    async def async_turn_off(self, **kwargs):
        await self.async_request(False)

