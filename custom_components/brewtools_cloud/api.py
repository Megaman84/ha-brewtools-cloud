"""Async Brewtools Cloud API transport and documented endpoints."""

import asyncio
from collections import deque
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from time import monotonic
from urllib.parse import quote

from .const import API_URL


class ApiError(Exception):
    """Sanitized failure, without response bodies or credentials."""

    def __init__(self, status=None):
        self.status = status
        super().__init__(f"Brewtools Cloud HTTP {status}" if status else "Invalid API response")


def retry_seconds(value):
    """Parse Retry-After, using a conservative default if absent or invalid."""
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        try:
            when = parsedate_to_datetime(value)
            return max(0, (when - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return 60


class RateLimit:
    """Share a sliding window among setup and runtime clients."""

    def __init__(self):
        self._lock = asyncio.Lock()
        self._requests = deque()
        self._commands = deque()
        self._blocked_until = 0.0

    def cooldown(self, delay):
        self._blocked_until = max(self._blocked_until, monotonic() + delay)

    async def acquire(self, command=False, *, wait=True):
        while True:
            async with self._lock:
                now = monotonic()
                delay = max(0, self._blocked_until - now)
                for window, capacity in ((self._requests, 120), (self._commands, 30)):
                    while window and now - window[0] >= 60:
                        window.popleft()
                    if (window is self._requests or command) and len(window) >= capacity:
                        delay = max(delay, 60 - (now - window[0]))
                if not delay:
                    self._requests.append(now)
                    if command:
                        self._commands.append(now)
                    return
            if not wait:
                raise ApiError(429)
            await asyncio.sleep(delay)


def _segment(value):
    value = str(value)
    if not value.isascii() or not value.isdecimal():
        raise ValueError("Expected a numeric Brewtools resource ID")
    return quote(value, safe="")


class BrewtoolsApi:
    """Use the host-managed session. Never follow redirects with credentials."""

    def __init__(self, session, token, limiter):
        self._session = session
        self._token = token
        self._limiter = limiter

    async def _request(self, method, path, *, command=False, **kwargs):
        from aiohttp import ClientError, ClientTimeout

        await self._limiter.acquire(command, wait=not command)
        try:
            async with self._session.request(
                method,
                API_URL + path,
                headers={"Authorization": f"Bearer {self._token}"},
                timeout=ClientTimeout(total=15),
                allow_redirects=False,
                **kwargs,
            ) as response:
                if response.status == 429:
                    self._limiter.cooldown(retry_seconds(response.headers.get("Retry-After")))
                if not 200 <= response.status < 300:
                    raise ApiError(response.status)
                result = await response.json()
        except (ClientError, TimeoutError, ValueError):
            raise ApiError() from None
        if not isinstance(result, dict):
            raise ApiError()
        return result

    async def me(self):
        return await self._request("GET", "/me")

    async def systems(self):
        return (await self._request("GET", "/systems")).get("data")

    async def system(self, system_id):
        return (await self._request("GET", f"/systems/{_segment(system_id)}")).get("data")

    async def submit_command(self, system_id, setting, value):
        return await self._request(
            "POST", f"/systems/{_segment(system_id)}/commands",
            command=True, json={"setting": setting, "value": value},
        )

    async def command_status(self, system_id, command_id):
        return await self._request(
            "GET", f"/systems/{_segment(system_id)}/commands/{_segment(command_id)}"
        )

    async def batches(self, page=1):
        if type(page) is not int or page < 1:
            raise ValueError("Expected a positive page number")
        return await self._request("GET", "/batches", params={"page": page})

    async def batch(self, batch_id):
        return await self._request("GET", self._batch_path(batch_id=batch_id))

    async def history(self, *, system_id=None, batch_id=None):
        return await self._request("GET", self._batch_path(system_id, batch_id) + "/history")

    async def notes(self, *, system_id=None, batch_id=None):
        return await self._request("GET", self._batch_path(system_id, batch_id) + "/notes")

    async def add_note(self, text, *, system_id=None, batch_id=None):
        if not isinstance(text, str) or not text.strip() or len(text) > 2000:
            raise ValueError("Expected note text of 1–2000 characters")
        return await self._request(
            "POST", self._batch_path(system_id, batch_id) + "/notes", json={"text": text}
        )

    @staticmethod
    def _batch_path(system_id=None, batch_id=None):
        if (system_id is None) == (batch_id is None):
            raise ValueError("Specify exactly one system or batch")
        if system_id is not None:
            return f"/systems/{_segment(system_id)}/batch"
        return f"/batches/{_segment(batch_id)}"

