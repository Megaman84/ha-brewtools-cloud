"""Device association and entity discovery."""

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


def setup_readings(entry, async_add_entities, readings, entity_class):
    coordinator = entry.runtime_data
    added = set()

    @callback
    def discover():
        entities = []
        for system in coordinator.data.values():
            for reading in readings:
                key = (system.id, reading.key)
                if key not in added and reading.applies(system):
                    entities.append(entity_class(coordinator, system.id, reading))
                    added.add(key)
        if entities:
            async_add_entities(entities)

    entry.async_on_unload(coordinator.async_add_listener(discover))
    discover()


class BrewtoolsEntity(CoordinatorEntity):
    """Use persistent system IDs and field paths for the registries."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, system_id, reading):
        super().__init__(coordinator)
        self.system_id = system_id
        self.reading = reading
        self._attr_unique_id = f"{system_id}_{reading.key}"
        self._attr_translation_key = reading.key

    @property
    def system(self):
        return self.coordinator.data.get(self.system_id)

    @property
    def available(self):
        return super().available and self.system is not None and self.reading.applies(self.system)

    @property
    def device_info(self):
        system = self.system
        return DeviceInfo(
            identifiers={(DOMAIN, str(self.system_id))},
            manufacturer="Brewtools",
            name=(system.value("name") if system else None) or f"Brewtools {self.system_id}",
            model=system.value("product") if system else None,
            sw_version=system.value("system.firmware_package_version") if system else None,
        )

    @property
    def reading_value(self):
        return self.system.value(self.reading.path) if self.system else None

