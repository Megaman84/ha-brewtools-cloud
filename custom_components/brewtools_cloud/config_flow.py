"""UI-only token setup, reauthentication and polling options."""

import probatio

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from . import make_api
from .api import ApiError
from .const import DOMAIN, INTERVALS
from .control_rules import FERMENTATION, SETTINGS, TEMPERATURE_TARGETS

TOKEN_SCHEMA = probatio.Schema(
    {probatio.Required("api_key"): selector.TextSelector(
        selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
    )}
)


class BrewtoolsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure one cloud account per Home Assistant instance."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        self._async_abort_entries_match()
        return await self._token_step("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._token_step("reauth_confirm", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._token_step("reconfigure", user_input)

    async def _token_step(self, step, user_input):
        errors = {}
        if user_input is not None:
            token = user_input["api_key"].strip()
            if not token or any(char.isspace() for char in token) or not token.isascii():
                errors["base"] = "invalid_auth"
            else:
                try:
                    await make_api(self.hass, token).me()
                except ApiError as err:
                    errors["base"] = (
                        "invalid_auth" if err.status in (401, 403)
                        else "rate_limited" if err.status == 429
                        else "cannot_connect"
                    )
                else:
                    if step == "reauth_confirm":
                        return self.async_update_reload_and_abort(
                            self._get_reauth_entry(), data_updates={"api_key": token}
                        )
                    if step == "reconfigure":
                        return self.async_update_reload_and_abort(
                            self._get_reconfigure_entry(), data_updates={"api_key": token}
                        )
                    self._async_abort_entries_match()
                    return self.async_create_entry(title="Brewtools Cloud", data={"api_key": token})
        return self.async_show_form(step_id=step, data_schema=TOKEN_SCHEMA, errors=errors)

    @staticmethod
    def async_get_options_flow(config_entry):
        return BrewtoolsOptionsFlow()


class BrewtoolsOptionsFlow(config_entries.OptionsFlowWithReload):
    """Set polling intervals or enable writes for one specific device."""

    async def async_step_init(self, user_input=None):
        return self.async_show_menu(step_id="init", menu_options=["polling", "choose_system"])

    async def async_step_polling(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=dict(self.config_entry.options) | user_input)
        return self.async_show_form(
            step_id="polling",
            data_schema=probatio.Schema({
                probatio.Required(key, default=self.config_entry.options.get(key, default)):
                probatio.All(probatio.Coerce(int), probatio.Range(min=default, max=3600))
                for key, default in INTERVALS.items()
            }),
        )

    async def async_step_choose_system(self, user_input=None):
        coordinator = self.config_entry.runtime_data
        systems = coordinator.data if coordinator else {}
        if not systems:
            return self.async_abort(reason="no_systems")
        if user_input is not None:
            system = systems.get(int(user_input["system_id"]))
            if system is None:
                return self.async_abort(reason="no_systems")
            self._system = system
            return await self.async_step_control()
        choices = [
            {"value": str(system.id), "label": f"{system.value('name') or 'Brewtools'} ({system.id})"}
            for system in systems.values()
        ]
        return self.async_show_form(
            step_id="choose_system",
            data_schema=probatio.Schema({
                probatio.Required("system_id"): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=choices)
                ),
            }),
        )

    async def async_step_control(self, user_input=None):
        system_id = str(self._system.id)
        options = dict(self.config_entry.options)
        controls = dict(options.get("control", {}))
        previous = controls.get(system_id, {})
        settings = SETTINGS[self._system.type]
        temperature = next(setting for setting in settings if setting.key in TEMPERATURE_TARGETS)
        required_bounds = {
            "temperature_min": temperature,
            "temperature_max": temperature,
        }
        if self._system.type == FERMENTATION:
            pressure = next(setting for setting in settings if setting.key == "pressure_setpoint")
            required_bounds.update(pressure_min=pressure, pressure_max=pressure)

        errors = {}
        if user_input is not None:
            if not user_input["enabled"]:
                controls.pop(system_id, None)
                return self.async_create_entry(data=options | {"control": controls})
            if any(key not in user_input for key in required_bounds):
                errors["base"] = "bounds_required"
            elif user_input["temperature_min"] > user_input["temperature_max"] or (
                "pressure_min" in required_bounds
                and user_input["pressure_min"] > user_input["pressure_max"]
            ):
                errors["base"] = "bounds_order"
            else:
                controls[system_id] = {"enabled": True, "system_type": self._system.type} | {
                    key: user_input[key] for key in required_bounds
                }
                return self.async_create_entry(data=options | {"control": controls})

        schema = {
            probatio.Required("enabled", default=previous.get("enabled", False)):
            selector.BooleanSelector(),
        }
        for key, setting in required_bounds.items():
            schema[probatio.Optional(key)] = selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=setting.minimum, max=setting.maximum, step=setting.step,
                    unit_of_measurement=setting.unit, mode=selector.NumberSelectorMode.BOX,
                )
            )
        return self.async_show_form(
            step_id="control",
            data_schema=self.add_suggested_values_to_schema(
                probatio.Schema(schema), user_input if user_input is not None else previous
            ),
            errors=errors,
        )
