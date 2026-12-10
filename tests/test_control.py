"""Offline tests for command safety and acknowledgement semantics."""

import asyncio
import importlib
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import AsyncMock, Mock, patch

ROOT = Path(__file__).resolve().parents[1]
package = types.ModuleType("brewtools_control_test")
package.__path__ = [str(ROOT / "custom_components" / "brewtools_cloud")]
sys.modules[package.__name__] = package
rules = importlib.import_module("brewtools_control_test.control_rules")
commands = importlib.import_module("brewtools_control_test.command")
models = importlib.import_module("brewtools_control_test.models")

FERMENTATION = {
    "enabled": True, "system_type": "fcs-fermentation",
    "temperature_min": 2, "temperature_max": 25, "pressure_min": 0, "pressure_max": 1,
}
BREWING = {
    "enabled": True, "system_type": "fcs-brewing",
    "temperature_min": 15, "temperature_max": 95,
}
LEGACY = BREWING | {"system_type": "btos"}


def payload(kind="fcs-fermentation", online=True, live=None):
    return {
        "id": 123, "type": kind, "online": online,
        "commands": [setting.key for setting in rules.SETTINGS[kind]],
        "live": live or {"temperature_setpoint": 18, "pressure_setpoint": 0.8},
    }


def check(raw, key, value, limits):
    system = models.System.parse(raw)
    setting = next(setting for setting in rules.SETTINGS[system.type] if setting.key == key)
    return rules.validate(system, setting, value, limits)


class RuleTests(unittest.TestCase):
    def assert_restricted(self, raw, key, value, limits, reason):
        with self.assertRaises(rules.ControlError) as raised:
            check(raw, key, value, limits)
        self.assertEqual(raised.exception.reason, reason)

    def test_command_translations_cover_every_control_and_option(self):
        for language in ("de", "en"):
            path = ROOT / "custom_components" / "brewtools_cloud" / "translations" / f"{language}.json"
            entities = json.loads(path.read_text(encoding="utf-8"))["entity"]
            for kind, settings in rules.SETTINGS.items():
                for setting in settings:
                    key = setting.key
                    if key == "heater_control_mode" and kind == rules.LEGACY:
                        key = "legacy_heater_control_mode"
                    item = entities[setting.platform][key]
                    if setting.choices:
                        self.assertEqual(set(item["state"]), set(setting.choices))

    def test_explicit_opt_in_offline_and_advertisement(self):
        raw = payload()
        self.assert_restricted(raw, "temperature_setpoint", 19, {}, "control_disabled")
        self.assert_restricted(raw | {"online": False}, "temperature_setpoint", 19, FERMENTATION, "offline")
        self.assert_restricted(raw | {"commands": []}, "temperature_setpoint", 19, FERMENTATION, "command_unavailable")

    def test_operating_limits_and_invalid_types(self):
        raw = payload()
        self.assertEqual(check(raw, "temperature_setpoint", 19, FERMENTATION), 19)
        for value in (26, float("nan"), True, -1):
            self.assert_restricted(raw, "temperature_setpoint", value, FERMENTATION, "invalid_value")
        self.assert_restricted(raw, "pressure_setpoint", 1.5, FERMENTATION, "invalid_value")
        raw["live"]["pressure_setpoint"] = 1.2
        self.assert_restricted(raw, "allow_gas_in", True, FERMENTATION, "invalid_value")
        self.assertFalse(check(raw, "allow_gas_in", False, FERMENTATION))

    def test_fcs_brewing_mode_stage_pause_and_remote_access(self):
        raw = payload("fcs-brewing", live={
            "remote_control_enabled": True, "active_ui_page": 2,
            "heater_control_mode": 1, "process_paused": False,
        })
        self.assert_restricted(raw, "temperature_target", 91, BREWING, "mode_restricted")
        self.assert_restricted(raw, "heater_percent", 30, BREWING, "mode_restricted")
        self.assertEqual(check(raw, "temperature_target", 90, BREWING), 90)
        self.assert_restricted(raw, "pump2_percent", 51, BREWING, "invalid_value")
        raw["live"].update(active_ui_page=4, current_recipe_stage={"mainStage": 2})
        self.assertEqual(check(raw, "timer2_time", 120, BREWING), 120)
        self.assert_restricted(raw, "timer2_time", 121, BREWING, "mode_restricted")
        self.assert_restricted(raw, "heater_control_mode", 0, BREWING, "mode_restricted")
        raw["live"]["process_paused"] = True
        self.assert_restricted(raw, "pump1_state", True, BREWING, "mode_restricted")
        raw["live"]["remote_control_enabled"] = False
        self.assert_restricted(raw, "temperature_target", 85, BREWING, "remote_disabled")

    def test_recipe_boil_timer_requires_known_addition_availability(self):
        raw = payload("fcs-brewing", live={
            "remote_control_enabled": True, "active_ui_page": 4,
            "process_paused": False, "current_recipe_stage": {"mainStage": 4},
        })
        self.assert_restricted(raw, "timer1_time", 120, BREWING, "mode_restricted")
        raw["system"] = {"recipe": {"boil_steps": []}}
        self.assertEqual(check(raw, "timer1_time", 120, BREWING), 120)

    def test_btos_manual_and_recipe_restrictions(self):
        raw = payload("btos", live={
            "remote_control_activated": True, "current_window": 2, "heater_control_mode": 2,
        })
        self.assert_restricted(raw, "temperature_setpoint", 60, LEGACY, "mode_restricted")
        self.assertEqual(check(raw, "heater_percentage", 20, LEGACY), 20)
        raw["live"].update(current_window=4, current_recipe_stage={"mainStage": 2})
        self.assert_restricted(raw, "timer_time_seconds", 60, LEGACY, "mode_restricted")
        self.assert_restricted(raw, "heater_percentage", 20, LEGACY, "mode_restricted")
        self.assertTrue(check(raw, "timer_is_running", True, LEGACY))
        raw["live"]["current_recipe_stage"]["mainStage"] = 4
        self.assertEqual(check(raw, "heater_percentage", 20, LEGACY), 20)


class TransactionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.api = AsyncMock()
        self.publish = Mock()
        self.controller = commands.CommandController(self.api, self.publish)
        self.api.system.return_value = payload()
        self.api.submit_command.return_value = {"data": {"id": 456, "status": "pending"}}
        self.api.command_status.return_value = {"data": {"status": "confirmed"}}

    async def execute(self, value=19, **kwargs):
        await self.controller.execute(123, "temperature_setpoint", value, FERMENTATION, **kwargs)

    async def test_confirmation_then_authoritative_readback(self):
        actual = payload(live={"temperature_setpoint": 17})
        self.api.system.side_effect = [payload(), actual]
        self.api.command_status.side_effect = [
            {"data": {"status": "pending"}}, {"data": {"status": "confirmed"}},
        ]
        with patch.object(commands.asyncio, "sleep", new_callable=AsyncMock) as sleep:
            await self.execute()
        self.assertEqual(sleep.await_count, 2)
        self.api.submit_command.assert_awaited_once_with(123, "temperature_setpoint", 19)
        self.assertEqual(self.api.system.await_count, 2)
        self.assertEqual(self.publish.call_args.args[0].value("live.temperature_setpoint"), 17)

    async def test_rejection_and_no_reply_both_read_back(self):
        for state, expected in (("rejected", "command_rejected"), ("no_reply", "command_unconfirmed")):
            self.api.reset_mock()
            self.api.command_status.return_value = {"data": {"status": state}}
            with patch.object(commands.asyncio, "sleep", new_callable=AsyncMock):
                with self.assertRaisesRegex(rules.ControlError, expected):
                    await self.execute()
            self.api.submit_command.assert_awaited_once()
            self.assertEqual(self.api.system.await_count, 2)

    async def test_502_is_not_retried_and_quarantines_subsequent_write(self):
        self.api.submit_command.side_effect = commands.ApiError(502)
        with self.assertRaises(commands.ApiError):
            await self.execute()
        self.assertEqual(self.api.system.await_count, 2)
        with self.assertRaisesRegex(rules.ControlError, "command_pending"):
            await self.execute()
        self.api.submit_command.assert_awaited_once()

    async def test_confirmed_without_readback_surfaces_failure(self):
        self.api.system.side_effect = [payload(), commands.ApiError(404)]
        with patch.object(commands.asyncio, "sleep", new_callable=AsyncMock):
            with self.assertRaisesRegex(rules.ControlError, "readback_failed"):
                await self.execute()
        self.api.submit_command.assert_awaited_once()
        self.publish.assert_called_once()

    async def test_offline_and_revoked_permission_never_submit(self):
        self.api.system.return_value = payload(online=False)
        with self.assertRaisesRegex(rules.ControlError, "offline"):
            await self.execute()
        self.api.system.return_value = payload()
        with self.assertRaisesRegex(rules.ControlError, "control_disabled"):
            await self.execute(authorized=lambda: False)
        self.api.submit_command.assert_not_awaited()

    async def test_same_system_serializes_until_readback(self):
        release = asyncio.Event()
        in_status = asyncio.Event()

        async def status(*args):
            in_status.set()
            await release.wait()
            return {"data": {"status": "confirmed"}}

        self.api.command_status.side_effect = status
        tick = asyncio.sleep
        with patch.object(commands.asyncio, "sleep", new_callable=AsyncMock):
            first = asyncio.create_task(self.execute(19))
            await in_status.wait()
            second = asyncio.create_task(self.execute(21))
            await tick(0)
            self.api.submit_command.assert_awaited_once()
            release.set()
            await asyncio.gather(first, second)
        self.assertEqual(
            [call.args[2] for call in self.api.submit_command.await_args_list], [19, 21]
        )
        self.assertEqual(self.api.system.await_count, 4)

