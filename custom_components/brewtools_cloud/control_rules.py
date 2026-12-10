"""Validate explicitly requested controls against current device state."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Setting:
    key: str
    minimum: float | None = None
    maximum: float | None = None
    step: float = 1
    choices: tuple[str, ...] = ()
    unit: str | None = None

    @property
    def platform(self):
        if self.choices:
            return "select"
        return "number" if self.minimum is not None else "switch"


def number(key, minimum, maximum, unit, step=1):
    return Setting(key, minimum, maximum, step, unit=unit)


FERMENTATION = "fcs-fermentation"
BREWING = "fcs-brewing"
LEGACY = "btos"

SETTINGS = {
    FERMENTATION: (
        number("temperature_setpoint", 0, 80, "°C", 0.1),
        number("pressure_setpoint", 0, 2, "bar", 0.01),
        number("density_manual_entry", 0.9, 1.2, None, 0.0001),
        Setting("allow_gas_in"),
    ),
    BREWING: (
        number("temperature_target", 0, 100, "°C", 0.1),
        Setting("temperature_selected_sensor", choices=("tank", "mash", "return")),
        Setting("heater_control_mode", choices=("auto", "mash", "boil")),
        Setting("heater_state"),
        number("heater_percent", 0, 100, "%"),
        Setting("pump1_state"),
        number("pump1_percent", 0, 100, "%"),
        Setting("pump2_state"),
        number("pump2_percent", 0, 50, "%"),
        number("timer1_time", 0, 14400, "s"),
        Setting("timer1_pause_state"),
        number("timer2_time", 0, 14400, "s"),
        Setting("timer2_pause_state"),
    ),
    LEGACY: (
        number("temperature_setpoint", 10, 90, "°C", 0.1),
        Setting("active_temperature_sensor", choices=("tank", "pump")),
        Setting("heater_control_mode", choices=("auto", "mash", "manual")),
        Setting("heater_state"),
        number("heater_percentage", 0, 100, "%"),
        Setting("pump_state"),
        number("pump_percentage", 0, 100, "%"),
        number("timer_time_seconds", 0, 14400, "s"),
        Setting("timer_is_running"),
    ),
}

TEMPERATURE_TARGETS = {"temperature_setpoint", "temperature_target"}
HEATER_MODES = (0, 1, 2)
BREWING_TIMERS = {"timer1_time", "timer2_time", "timer1_pause_state", "timer2_pause_state"}
BOIL, MASH, HOP_STAND = 4, 2, 5


class ControlError(Exception):
    """A safe, translatable control failure."""

    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)


def numeric(value):
    return type(value) in (int, float) and isfinite(value)


def bounds(setting, limits):
    if setting.key in TEMPERATURE_TARGETS:
        return max(setting.minimum, limits["temperature_min"]), min(
            setting.maximum, limits["temperature_max"]
        )
    if setting.key == "pressure_setpoint":
        return max(setting.minimum, limits["pressure_min"]), min(
            setting.maximum, limits["pressure_max"]
        )
    return setting.minimum, setting.maximum


def advertised(system, key):
    commands = system.value("commands")
    return isinstance(commands, list) and key in commands


def validate(system, setting, value, limits):
    """Return a JSON value after validating permissions, range and live interlocks."""
    if not limits.get("enabled") or limits.get("system_type") != system.type:
        raise ControlError("control_disabled")
    if system.value("online") is not True:
        raise ControlError("offline")
    key = setting.key
    if not advertised(system, key):
        raise ControlError("command_unavailable")
    if setting.choices:
        if type(value) is not int or not 0 <= value < len(setting.choices):
            raise ControlError("invalid_value")
    elif setting.platform == "switch":
        if type(value) is not bool:
            raise ControlError("invalid_value")
    else:
        low, high = bounds(setting, limits)
        if not numeric(value) or not low <= value <= high:
            raise ControlError("invalid_value")
        if setting.step == 1:
            if value != int(value):
                raise ControlError("invalid_value")
            value = int(value)

    if system.type == FERMENTATION:
        if key == "allow_gas_in" and value:
            pressure = system.value("live.pressure_setpoint")
            if not numeric(pressure) or not limits["pressure_min"] <= pressure <= limits["pressure_max"]:
                raise ControlError("invalid_value")
    elif system.type == BREWING:
        _validate_brewing(system, key, value, limits)
    elif system.type == LEGACY:
        _validate_legacy(system, key, value, limits)
    return value


def _check_heat_target(system, target_key, mode, limits):
    if mode == 2:
        return
    target = system.value(f"live.{target_key}")
    if not numeric(target) or not limits["temperature_min"] <= target <= limits["temperature_max"]:
        raise ControlError("invalid_value")


def _validate_brewing(system, key, value, limits):
    page = system.value("live.active_ui_page")
    mode = system.value("live.heater_control_mode")
    stage = system.value("live.current_recipe_stage.mainStage")
    if system.value("live.remote_control_enabled") is not True:
        raise ControlError("remote_disabled")
    if page not in (2, 4):
        raise ControlError("mode_restricted")
    if key in BREWING_TIMERS or key in {"heater_state", "pump1_state", "pump2_state"}:
        if system.value("live.process_paused") is not False:
            raise ControlError("mode_restricted")
    if key == "temperature_target" and (mode not in (0, 1) or (mode == 1 and value > 90)):
        raise ControlError("mode_restricted")
    if key == "heater_percent" and mode != 2:
        raise ControlError("mode_restricted")
    if key == "heater_state" and value:
        if mode not in HEATER_MODES:
            raise ControlError("mode_restricted")
        _check_heat_target(system, "temperature_target", mode, limits)
    if key == "heater_control_mode":
        if page == 4:
            raise ControlError("mode_restricted")
        if system.value("live.heater_state") is not False:
            _check_heat_target(system, "temperature_target", value, limits)
    if page == 4 and key == "temperature_selected_sensor" and value == 1 and stage not in (1, 2, 6):
        raise ControlError("mode_restricted")
    if page == 4 and key in BREWING_TIMERS:
        _validate_brewing_recipe_timer(system, key, value, stage)


def _validate_brewing_recipe_timer(system, key, value, stage):
    if key == "timer2_time" and stage == MASH and value % 60 == 0:
        return
    if key == "timer1_time" and value % 60 == 0:
        if stage == HOP_STAND:
            return
        # The API exposes the additions list but does not expose pending acknowledgement.
        if stage == BOIL and system.value("system.recipe.boil_steps") == []:
            return
    if key in {"timer1_pause_state", "timer2_pause_state"} and stage in (MASH, BOIL, HOP_STAND):
        return
    raise ControlError("mode_restricted")


def _validate_legacy(system, key, value, limits):
    window = system.value("live.current_window")
    mode = system.value("live.heater_control_mode")
    stage = system.value("live.current_recipe_stage.mainStage")
    if system.value("live.remote_control_activated") is not True:
        raise ControlError("remote_disabled")
    if window not in (2, 4):
        raise ControlError("mode_restricted")
    if key == "temperature_setpoint" and mode not in (0, 1):
        raise ControlError("mode_restricted")
    if key == "heater_state" and value:
        if mode not in HEATER_MODES:
            raise ControlError("mode_restricted")
        _check_heat_target(system, "temperature_setpoint", mode, limits)
    if key == "heater_control_mode" and window == 2 and system.value("live.heater_state") is not False:
        _check_heat_target(system, "temperature_setpoint", value, limits)
    if window == 2 and key == "heater_percentage" and mode != 2:
        raise ControlError("mode_restricted")
    if window == 4 and (
        key in {"temperature_setpoint", "heater_control_mode", "timer_time_seconds"}
        or (key == "heater_percentage" and stage not in (3, BOIL, 6))
        or (key == "timer_is_running" and stage not in (MASH, BOIL))
    ):
        raise ControlError("mode_restricted")

