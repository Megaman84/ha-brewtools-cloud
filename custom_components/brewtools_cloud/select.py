"""Brewtools indexed settings."""

from homeassistant.components.select import SelectEntity

from .control_entity import BrewtoolsControl, setup_controls


async def async_setup_entry(hass, entry, async_add_entities):
    setup_controls(entry, async_add_entities, "select", BrewtoolsSelect)


class BrewtoolsSelect(BrewtoolsControl, SelectEntity):
    def __init__(self, coordinator, system, setting, limits):
        super().__init__(coordinator, system, setting, limits)
        self._attr_options = list(setting.choices)

    @property
    def current_option(self):
        value = self.reading_value
        if type(value) is int and 0 <= value < len(self.options):
            return self.options[value]
        return None

    async def async_select_option(self, option):
        await self.async_request(self.options.index(option))

