"""Discover systems and refresh detail telemetry on independent schedules."""

from datetime import timedelta
import logging
from time import monotonic

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import ApiError
from .command import CommandController
from .const import DOMAIN, INTERVALS, SUPPORTED_TYPES
from .models import System

_LOGGER = logging.getLogger(__name__)


class BrewtoolsCoordinator(DataUpdateCoordinator):
    """Use one polling loop without delaying slow devices to the BTOS cadence."""

    def __init__(self, hass, entry, api, command_locks, uncertain_commands):
        self.api = api
        self.intervals = {key: entry.options.get(key, default) for key, default in INTERVALS.items()}
        self.control = entry.options.get("control", {})
        self.commands = CommandController(api, self._publish_system, command_locks, uncertain_commands)
        self._next_discovery = 0.0
        self._known = set()
        self._next_detail = {}
        self._systems = {}
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=timedelta(seconds=min(self.intervals.values())),
        )

    def _publish_system(self, system):
        self._systems[system.id] = system
        self._next_detail[system.id] = monotonic() + self._interval(system)
        self.async_set_updated_data(dict(self._systems))

    def _interval(self, system):
        if system.value("online") is not True:
            return self.intervals["idle_interval"]
        if system.active_btos:
            return self.intervals["btos_active_interval"]
        if system.type == "btos":
            return self.intervals["idle_interval"]
        return self.intervals["fcs_interval"]

    async def _async_update_data(self):
        try:
            if monotonic() >= self._next_discovery:
                rows = await self.api.systems()
                if not isinstance(rows, list) or any(
                    not isinstance(row, dict) or type(row.get("id")) is not int
                    for row in rows
                ):
                    raise ApiError()
                self._known = {
                    row["id"] for row in rows
                    if "type" not in row or row["type"] is None or row["type"] in SUPPORTED_TYPES
                }
                self._systems = {k: v for k, v in self._systems.items() if k in self._known}
                self._next_detail = {k: v for k, v in self._next_detail.items() if k in self._known}
                self._next_discovery = monotonic() + self.intervals["idle_interval"]

            for system_id in sorted(self._known):
                if monotonic() < self._next_detail.get(system_id, 0):
                    continue
                try:
                    lock = self.commands.locks[system_id]
                    if lock.locked():
                        continue
                    async with lock:
                        system = System.parse(await self.api.system(system_id))
                except ApiError as err:
                    if err.status in (403, 404):
                        self._systems.pop(system_id, None)
                        self._next_detail[system_id] = monotonic() + self.intervals["idle_interval"]
                        continue
                    raise
                if system is None:
                    self._systems.pop(system_id, None)
                    interval = self.intervals["idle_interval"]
                else:
                    if system.id != system_id:
                        raise ApiError()
                    self._systems[system_id] = system
                    interval = self._interval(system)
                self._next_detail[system_id] = monotonic() + interval
        except ApiError as err:
            if err.status == 401:
                raise ConfigEntryAuthFailed from err
            raise UpdateFailed(str(err)) from err
        return dict(self._systems)

