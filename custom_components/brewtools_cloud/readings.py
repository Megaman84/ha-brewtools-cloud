"""Documented system fields exposed by the read-only platforms."""

from dataclasses import dataclass
import re

SYSTEM_GROUP = {"fcs-fermentation": "f", "fcs-brewing": "m", "btos": "l"}


@dataclass(frozen=True)
class Reading:
    path: str
    groups: str
    unit: str | None = None

    @property
    def key(self):
        return re.sub(r"([a-z])([A-Z])", r"\1_\2", self.path.replace(".", "_")).lower()

    def applies(self, system):
        return SYSTEM_GROUP[system.type] in self.groups


SENSORS = (
    Reading("live.temperature_selected_sensor_value", "f", "°C"),
    Reading("live.temperature_1", "f", "°C"),
    Reading("live.temperature_2", "f", "°C"),
    Reading("live.temperature_density_sensor", "f", "°C"),
    Reading("live.pressure", "f", "bar"),
    Reading("live.pressure_setpoint", "f", "bar"),
    Reading("live.density_value", "f", None),
    Reading("live.density_manual_entry", "f", None),
    Reading("live.temperature_selected_sensor_idx", "f", None),
    Reading("live.state_relay_4_polarity", "f", None),
    Reading("system.qp_current_step", "f", None),
    Reading("system.qp_total_steps", "f", None),
    Reading("live.calculated_tank_volume", "f", "L"),
    Reading("live.agitator_rpm", "f", "rpm"),
    Reading("system.qp_elapsed_hours", "f", "h"),
    Reading("system.qp_total_time_hours", "f", "h"),
    Reading("system.firmware_package_version", "fm", None),
    Reading("live.current_total", "f", "A"),
    Reading("live.current_display", "f", "A"),
    Reading("live.current_relay_1", "f", "A"),
    Reading("live.current_relay_2", "f", "A"),
    Reading("live.current_relay_3", "f", "A"),
    Reading("live.current_relay_4", "f", "A"),
    Reading("live.current_can_1", "f", "A"),
    Reading("live.current_can_2", "f", "A"),
    Reading("live.current_can_3", "f", "A"),
    Reading("live.current_can_4", "f", "A"),
    Reading("live.current_acc_1", "f", "A"),
    Reading("live.current_acc_2", "f", "A"),
    Reading("live.temperature_setpoint", "fl", "°C"),
    Reading("live.temperature_tank", "ml", "°C"),
    Reading("live.temperature_mash", "ml", "°C"),
    Reading("live.temperature_return", "ml", "°C"),
    Reading("live.temperature_hlt", "m", "°C"),
    Reading("live.temperature_target", "m", "°C"),
    Reading("live.temperature_target_hlt", "m", "°C"),
    Reading("live.temperature_pump", "l", "°C"),
    Reading("live.current_l1", "m", "A"),
    Reading("live.current_l2", "m", "A"),
    Reading("live.current_l3", "m", "A"),
    Reading("live.heater_percent", "m", "%"),
    Reading("live.pump1_percent", "m", "%"),
    Reading("live.pump2_percent", "m", "%"),
    Reading("live.heater_percentage", "l", "%"),
    Reading("live.pump_percentage", "l", "%"),
    Reading("live.timer1_time", "m", "s"),
    Reading("live.timer2_time", "m", "s"),
    Reading("live.timer_time_seconds", "l", "s"),
    Reading("live.heater_control_mode", "ml", None),
    Reading("live.current_recipe_stage.mainStage", "ml", None),
    Reading("live.current_recipe_stage.subStage", "ml", None),
    Reading("live.current_recipe_stage.secondsRemaining", "ml", "s"),
    Reading("live.temperature_selected_sensor", "m", None),
    Reading("system.recipe.recipe_name", "m", None),
    Reading("live.active_temperature_sensor", "l", None),
    Reading("live.current_window", "l", None),
    Reading("live.active_ui_page", "fm", None),
    Reading("system.received_at", "fm", None),
    Reading("batch.name", "fml", None),
    Reading("last_seen_at", "fml", None),
    Reading("live.received_at", "fml", None),
)

BINARY_SENSORS = (
    Reading("live.state_relay_1", "f", None),
    Reading("live.state_relay_2", "f", None),
    Reading("live.state_relay_3", "f", None),
    Reading("live.state_relay_4", "f", None),
    Reading("live.state_can_1", "f", None),
    Reading("live.state_can_2", "f", None),
    Reading("live.state_can_3", "f", None),
    Reading("live.state_can_4", "f", None),
    Reading("online", "fml", None),
    Reading("alarms", "fml", None),
    Reading("warnings", "fml", None),
    Reading("live.process_paused", "fm", None),
    Reading("live.allow_gas_in", "f", None),
    Reading("live.agitator_enable", "f", None),
    Reading("live.external_relay_state", "f", None),
    Reading("system.qp_cc_enabled", "f", None),
    Reading("live.heater_state", "ml", None),
    Reading("live.current_recipe_stage.recipeTimerIsRunning", "ml", None),
    Reading("live.hlt_state", "m", None),
    Reading("live.pump1_state", "m", None),
    Reading("live.pump2_state", "m", None),
    Reading("live.timer1_pause_state", "m", None),
    Reading("live.timer2_pause_state", "m", None),
    Reading("live.remote_control_enabled", "m", None),
    Reading("live.pump_state", "l", None),
    Reading("live.timer_is_running", "l", None),
    Reading("live.remote_control_activated", "l", None),
)

