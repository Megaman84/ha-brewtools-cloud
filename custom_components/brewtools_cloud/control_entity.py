"""Shared command entity behavior for numbers, switches and selects."""

from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError

from .api import ApiError
from .const import DOMAIN
from .control_rules import ControlError, SETTINGS, advertised
from .entity import BrewtoolsEntity
from .readings import Reading

HTTP_ERRORS = {
    401: "invalid_auth",
    403: "permission_denied",
    404: "command_unavailable",
    409: "offline",
    422: "invalid_value",
    429: "rate_limited",
    502: "command_unconfirmed",
}


def setup_controls(entry, async_add_entities, platform, entity_class):
    coordinator = entry.runtime_data
    added = set()

    @callback
    def discover():
        entities = []
        for system in coordinator.data.values():
            limits = coordinator.control.get(str(system.id), {})
            if not limits.get("enabled") or limits.get("system_type") != system.type:
                continue
            for setting in SETTINGS[system.type]:
                key = (system.id, setting.key)
                if key not in added and setting.platform == platform and advertised(system, setting.key):
                    entities.append(entity_class(coordinator, system, setting, limits))
                    added.add(key)
        if entities:
            async_add_entities(entities)

    entry.async_on_unload(coordinator.async_add_listener(discover))
    discover()


class BrewtoolsControl(BrewtoolsEntity):
    """Expose the actual reading and send only explicit user requests."""

    def __init__(self, coordinator, system, setting, limits):
        super().__init__(coordinator, system.id, Reading(f"live.{setting.key}", "fml"))
        self.setting = setting
        self.limits = limits
        self.system_type = system.type
        self._attr_unique_id = f"{system.id}_control_{setting.key}"
        self._attr_translation_key = setting.key
        if setting.key == "heater_control_mode" and system.type == "btos":
            self._attr_translation_key = "legacy_heater_control_mode"

    @property
    def available(self):
        return (
            super().available
            and self.system.type == self.system_type
            and self.system.value("online") is True
            and advertised(self.system, self.setting.key)
        )

    def _authorized(self):
        current = self.coordinator.config_entry.options.get("control", {})
        return current.get(str(self.system_id)) == self.limits

    async def async_request(self, value):
        try:
            await self.coordinator.commands.execute(
                self.system_id, self.setting.key, value, self.limits,
                authorized=self._authorized,
            )
        except ControlError as err:
            reason = err.reason
        except ApiError as err:
            reason = HTTP_ERRORS.get(err.status, "cannot_connect")
            if err.status == 401:
                self.coordinator.config_entry.async_start_reauth(self.hass)
        else:
            return
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key=reason)

