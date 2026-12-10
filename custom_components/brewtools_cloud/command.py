"""Serialized command transactions with authoritative readback."""

import asyncio
from collections import defaultdict
from time import monotonic

from .api import ApiError
from .control_rules import ControlError, SETTINGS, validate
from .models import System


class CommandController:
    """A device stays locked through acknowledgement and readback."""

    def __init__(self, api, publish, locks=None, uncertain=None):
        self.api = api
        self.publish = publish
        self.locks = locks if locks is not None else defaultdict(asyncio.Lock)
        self.uncertain = uncertain if uncertain is not None else {}

    async def read(self, system_id):
        system = System.parse(await self.api.system(system_id))
        if system is None or system.id != system_id:
            raise ApiError()
        return system

    async def execute(self, system_id, key, value, limits, *, authorized=lambda: True):
        if not limits.get("enabled"):
            raise ControlError("control_disabled")
        async with self.locks[system_id]:
            if monotonic() < self.uncertain.get(system_id, 0):
                raise ControlError("command_pending")
            self.uncertain.pop(system_id, None)
            try:
                async with asyncio.timeout(15):
                    system = await self.read(system_id)
            except TimeoutError:
                raise ControlError("cannot_connect") from None
            self.publish(system)
            setting = next((item for item in SETTINGS[system.type] if item.key == key), None)
            if setting is None:
                raise ControlError("command_unavailable")
            value = validate(system, setting, value, limits)
            if not authorized():
                raise ControlError("control_disabled")
            await self._exchange(system_id, key, value)

    async def _exchange(self, system_id, key, value):
        # If delivery is uncertain, allow the Cloud's 30-second reply window to expire.
        self.uncertain[system_id] = monotonic() + 35
        failure = None
        submitted = False
        try:
            async with asyncio.timeout(35):
                response = await self.api.submit_command(system_id, key, value)
                submitted = True
                command = response.get("data")
                if not isinstance(command, dict) or type(command.get("id")) is not int:
                    raise ControlError("command_unconfirmed")
                command_id = command["id"]
                if command.get("system_id", system_id) != system_id:
                    raise ControlError("command_unconfirmed")
                while True:
                    await asyncio.sleep(2)
                    status = (await self.api.command_status(system_id, command_id)).get("data")
                    if not isinstance(status, dict):
                        raise ControlError("command_unconfirmed")
                    if status.get("id", command_id) != command_id or status.get("system_id", system_id) != system_id:
                        raise ControlError("command_unconfirmed")
                    state = status.get("status")
                    if state == "pending":
                        continue
                    if state in ("confirmed", "rejected", "no_reply"):
                        self.uncertain.pop(system_id, None)
                    if state == "confirmed":
                        break
                    if state == "rejected":
                        raise ControlError("command_rejected")
                    raise ControlError("command_unconfirmed")
        except ApiError as err:
            # Even a status-query failure may leave a sent command pending.
            if not submitted and err.status in (401, 403, 404, 409, 422, 429):
                self.uncertain.pop(system_id, None)
            failure = err
        except ControlError as err:
            failure = err
        except TimeoutError:
            failure = ControlError("command_unconfirmed")

        try:
            async with asyncio.timeout(15):
                system = await self.read(system_id)
        except (ApiError, TimeoutError) as err:
            if isinstance(err, ApiError) and err.status == 401:
                raise
            if failure is None:
                raise ControlError("readback_failed") from None
        else:
            self.publish(system)
        if failure is not None:
            raise failure

