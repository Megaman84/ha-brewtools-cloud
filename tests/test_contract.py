"""Run offline with Python's standard library and simulated HTTP responses."""

from datetime import datetime, timedelta, timezone
import importlib
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "brewtools_cloud"

# Load the transport independently of Home Assistant's integration entry points.
package = types.ModuleType("brewtools_test")
package.__path__ = [str(COMPONENT)]
sys.modules[package.__name__] = package
api = importlib.import_module("brewtools_test.api")
models = importlib.import_module("brewtools_test.models")
readings = importlib.import_module("brewtools_test.readings")
batch_data = importlib.import_module("brewtools_test.batch_data")
fermentation = importlib.import_module("brewtools_test.fermentation")


class Response:
    def __init__(self, status, payload, headers=None):
        self.status = status
        self.payload = payload
        self.headers = headers or {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return None

    async def json(self):
        return self.payload


class ClientTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        aiohttp = types.ModuleType("aiohttp")
        aiohttp.ClientTimeout = Mock()
        aiohttp.ClientError = type("ClientError", (Exception,), {})
        patcher = patch.dict(sys.modules, {"aiohttp": aiohttp})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.session = Mock()
        self.limiter = api.RateLimit()
        self.client = api.BrewtoolsApi(self.session, object(), self.limiter)

    async def test_all_documented_routes(self):
        self.session.request.return_value = Response(200, {"data": []})
        cases = (
            (self.client.me(), "GET", "/me"),
            (self.client.systems(), "GET", "/systems"),
            (self.client.system(123), "GET", "/systems/123"),
            (self.client.submit_command(123, "temperature_setpoint", 19), "POST", "/systems/123/commands"),
            (self.client.command_status(123, 789), "GET", "/systems/123/commands/789"),
            (self.client.history(system_id=123), "GET", "/systems/123/batch/history"),
            (self.client.notes(system_id=123), "GET", "/systems/123/batch/notes"),
            (self.client.add_note("Test", system_id=123), "POST", "/systems/123/batch/notes"),
            (self.client.batches(2), "GET", "/batches"),
            (self.client.batch(456), "GET", "/batches/456"),
            (self.client.history(batch_id=456), "GET", "/batches/456/history"),
            (self.client.notes(batch_id=456), "GET", "/batches/456/notes"),
            (self.client.add_note("Test", batch_id=456), "POST", "/batches/456/notes"),
        )
        for operation, method, path in cases:
            await operation
            args, kwargs = self.session.request.call_args
            self.assertEqual(args, (method, api.API_URL + path))
            self.assertFalse(kwargs["allow_redirects"])
        self.assertEqual(len(self.limiter._commands), 1)
        self.assertEqual(self.session.request.call_args_list[8].kwargs["params"], {"page": 2})
        self.assertEqual(
            self.session.request.call_args_list[3].kwargs["json"],
            {"setting": "temperature_setpoint", "value": 19},
        )

    async def test_error_status_has_no_response_body(self):
        for status in (301, 401, 403, 404, 409, 422, 502):
            self.session.request.return_value = Response(status, {"message": "private"})
            with self.assertRaises(api.ApiError) as raised:
                await self.client.me()
            self.assertEqual(raised.exception.status, status)
            self.assertNotIn("private", str(raised.exception))

    async def test_rate_limit_respects_retry_after_without_retrying(self):
        self.session.request.return_value = Response(429, {}, {"Retry-After": "11"})
        with patch.object(api, "monotonic", return_value=80):
            with self.assertRaises(api.ApiError):
                await self.client.me()
        self.assertEqual(self.limiter._blocked_until, 91)
        self.session.request.assert_called_once()

    async def test_sliding_windows(self):
        for is_command, capacity in ((False, 120), (True, 30)):
            clock = [0]
            limiter = api.RateLimit()

            async def advance(delay):
                self.assertEqual(delay, 60)
                clock[0] += delay

            with patch.object(api, "monotonic", side_effect=lambda: clock[0]):
                with patch.object(api.asyncio, "sleep", side_effect=advance) as sleep:
                    for _ in range(capacity + 1):
                        await limiter.acquire(is_command)
                    sleep.assert_awaited_once()

    async def test_command_aborts_instead_of_waiting_in_rate_limit_queue(self):
        with patch.object(api, "monotonic", return_value=80):
            self.limiter.cooldown(10)
            with self.assertRaises(api.ApiError) as raised:
                await self.client.submit_command(123, "temperature_setpoint", 19)
        self.assertEqual(raised.exception.status, 429)
        self.session.request.assert_not_called()

    async def test_invalid_inputs_never_send_requests(self):
        with self.assertRaises(ValueError):
            await self.client.system("../me")
        with self.assertRaises(ValueError):
            await self.client.add_note(" ")
        with self.assertRaises(ValueError):
            await self.client.history(system_id=123, batch_id=456)
        self.session.request.assert_not_called()


class ModelTests(unittest.TestCase):
    def test_missing_and_zero_are_distinct(self):
        fermenter = models.System.parse({
            "id": 123, "type": "fcs-fermentation", "future_field": {},
            "live": {"temperature_1": 0, "temperature_2": None, "current_relay_2": 0},
        })
        self.assertEqual(fermenter.value("live.temperature_1"), 0)
        self.assertEqual(fermenter.value("live.current_relay_2"), 0)
        self.assertIsNone(fermenter.value("live.temperature_2"))
        self.assertIsNone(fermenter.value("system.firmware_package_version"))

    def test_btos_missing_probe_sentinel_and_screen(self):
        legacy = models.System.parse({
            "id": 123, "type": "btos",
            "live": {"current_window": 4, "temperature_pump": 0, "pump_percentage": 0},
        })
        self.assertTrue(legacy.active_btos)
        self.assertIsNone(legacy.value("live.temperature_pump"))
        self.assertEqual(legacy.value("live.pump_percentage"), 0)

    def test_translation_keys_match_all_readings(self):
        for lang in ("de", "en"):
            with (COMPONENT / "translations" / f"{lang}.json").open(encoding="utf-8") as file:
                translations = json.load(file)["entity"]
            for platform, descriptions in (
                ("sensor", readings.SENSORS), ("binary_sensor", readings.BINARY_SENSORS),
            ):
                keys = [reading.key for reading in descriptions]
                self.assertEqual(len(keys), len(set(keys)))
                self.assertEqual(set(keys), set(translations[platform]))



class BatchDataTests(unittest.TestCase):
    def test_pagination_never_exposes_cloud_urls(self):
        result = batch_data.archive_page({
            "data": [{"id": 120, "name": "Kellerpils", "private": "skip"}],
            "links": {"next": "https://example.test/next"},
            "meta": {"total": 51},
        }, 1)
        self.assertEqual(result, {"batches": [{"id": 120, "name": "Kellerpils"}],
                                 "page": 1, "has_next": True, "total": 51})

    def test_empty_last_page_and_note_projection(self):
        self.assertFalse(batch_data.archive_page({"data": [], "links": {"next": None}}, 2)["has_next"])
        self.assertEqual(batch_data.notes_list({"data": [{"id": 2, "text": "Probe", "private": 3}]}),
                         [{"id": 2, "text": "Probe"}])

    def test_batch_runs_preserve_timestamps(self):
        result = batch_data.batch_details({"data": {"id": 3, "runs": [
            {"id": 2, "started_at": "2026-12-10T12:15:00+01:00", "future_field": True}
        ]}})
        self.assertEqual(result["batch"]["runs"], [{"id": 2, "started_at": "2026-12-10T12:15:00+01:00"}])

    def test_batch_history_preserves_per_run_intervals_and_points(self):
        time = "2026-12-10T12:15:00+01:00"
        short = {"run_id": 1, "interval_seconds": 60, "series": {
            "density_value": [[time, 1.0125], [time, None]],
            "unknown_future_series": [[time, 6]],
        }}
        long = {"run_id": 2, "interval_seconds": 180, "series": {"pressure": [[time, 0]]}}
        self.assertEqual(batch_data.batch_history({"data": short}, active=True),
                         {"runs": [{"run_id": 1, "interval_seconds": 60,
                                    "series": {"density_value": [[time, 1.0125]]}}]})
        result = batch_data.batch_history({"data": [short, long]}, active=False)
        self.assertEqual([run["interval_seconds"] for run in result["runs"]], [60, 180])
        self.assertEqual(result["runs"][1]["series"]["pressure"], [[time, 0]])


class FermentationTests(unittest.TestCase):
    now = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)

    def inputs(self, values):
        return (
            {"started_at": (self.now - timedelta(hours=72)).isoformat(), "interval_seconds": 60,
             "series": {"density_value": [[(self.now - timedelta(hours=hour)).isoformat(), sg] for hour, sg in values]}},
            models.System.parse({"id": 123, "type": "fcs-fermentation", "online": True, "live": {
                "density_value": 1.0125, "temperature_selected_sensor_value": 18.5,
                "temperature_setpoint": 19, "pressure": 0.8, "pressure_setpoint": 0.9,
            }}),
        )

    def test_analysis_uses_explicit_original_gravity(self):
        run, system = self.inputs([(hour, 1.0125) for hour in range(49)])
        result = fermentation.summarize(run, system, 1.050, self.now)
        self.assertEqual(result["attenuation_percent"], 75)
        self.assertEqual(result["estimated_abv_percent"], 4.92)
        self.assertEqual(result["duration_hours"], 72)
        self.assertEqual(result["temperature_delta_c"], -.5)
        self.assertEqual(result["pressure_delta_bar"], -.1)
        self.assertEqual(result["change_48h_plato"], 0)
        self.assertTrue(result["stable_24h"])
        self.assertIsNone(fermentation.summarize(run, system, now=self.now)["estimated_abv_percent"])

    def test_sparse_data_and_stale_history_do_not_claim_stability(self):
        run, system = self.inputs([(0, 1.012), (24, 1.014)])
        self.assertIsNone(fermentation.summarize(run, system, now=self.now)["stable_24h"])
        run, system = self.inputs([(hour, 1.014) for hour in range(4, 50)])
        result = fermentation.summarize(run, system, now=self.now)
        self.assertIsNone(result["stable_24h"])
        self.assertIsNone(result["change_24h_plato"])

    def test_falling_density_not_stable_and_invalid_original_ignored(self):
        run, system = self.inputs([(hour, 1.012 + hour*.0001) for hour in range(49)])
        result = fermentation.summarize(run, system, 1.001, self.now)
        self.assertLess(result["change_24h_plato"], 0)
        self.assertFalse(result["stable_24h"])
        self.assertIsNone(result["estimated_abv_percent"])
