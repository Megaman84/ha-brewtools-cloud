"""Home Assistant integration for Brewtools Cloud."""

from collections import defaultdict
import asyncio

from homeassistant.const import Platform
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import BrewtoolsApi, RateLimit
from .batch_services import async_setup_services
from .const import DOMAIN
from .coordinator import BrewtoolsCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = (Platform.SENSOR, Platform.BINARY_SENSOR, Platform.NUMBER, Platform.SWITCH, Platform.SELECT)


def make_api(hass, token):
    limiter = hass.data.setdefault(DOMAIN, RateLimit())
    return BrewtoolsApi(async_get_clientsession(hass), token, limiter)


async def async_setup(hass, config):
    async_setup_services(hass)
    return True


async def async_setup_entry(hass, entry):
    shared = hass.data.setdefault(f"{DOMAIN}_command_state", (defaultdict(asyncio.Lock), {}))
    coordinator = BrewtoolsCoordinator(hass, entry, make_api(hass, entry.data["api_key"]), *shared)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

