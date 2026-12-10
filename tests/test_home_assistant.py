"""Integration lifecycle tests for the Home Assistant test environment."""

from unittest.mock import AsyncMock, patch

from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.brewtools_cloud.api import ApiError

DOMAIN = "brewtools_cloud"
pytestmark = pytest.mark.usefixtures("enable_custom_integrations")


async def test_lifecycle_and_dynamic_discovery(hass):
    entry = MockConfigEntry(domain=DOMAIN, data={"api_key": object_token()})
    entry.add_to_hass(hass)
    api = AsyncMock()
    api.systems.return_value = [{"id": 123, "type": "fcs-fermentation"}]
    api.system.side_effect = lambda sid: {
        "id": sid, "type": "fcs-fermentation", "name": f"Tank {sid}", "online": True,
        "live": {"temperature_1": 19, "temperature_2": None},
    }
    with patch("custom_components.brewtools_cloud.make_api", return_value=api):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        coordinator = entry.runtime_data
        registry = er.async_get(hass)
        probe = registry.async_get_entity_id("sensor", DOMAIN, "123_live_temperature_1")
        assert probe is not None
        assert float(hass.states.get(probe).state) == 19
        assert dr.async_get(hass).async_get_device_by_identifier((DOMAIN, "123"), entry.entry_id)

        api.systems.return_value.append({"id": 124, "type": "fcs-fermentation"})
        coordinator._next_discovery = 0
        await coordinator.async_refresh()
        await hass.async_block_till_done()
        assert registry.async_get_entity_id("sensor", DOMAIN, "124_live_temperature_1")
        assert await hass.config_entries.async_unload(entry.entry_id)
        unloaded = hass.states.get(probe)
        assert unloaded is None or unloaded.state == "unavailable"
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert registry.async_get_entity_id("sensor", DOMAIN, "123_live_temperature_1") == probe


def object_token():
    """Synthetic input used solely with a patched API."""
    return str(id(object()))


async def test_config_flow_rejects_401(hass):
    api = AsyncMock()
    api.me.side_effect = ApiError(401)
    with patch("custom_components.brewtools_cloud.config_flow.make_api", return_value=api):
        form = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        result = await hass.config_entries.flow.async_configure(
            form["flow_id"], {"api_key": object_token()}
        )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}



async def test_reauth_updates_existing_entry(hass):
    entry = MockConfigEntry(domain=DOMAIN, data={"api_key": object_token()})
    entry.add_to_hass(hass)
    replacement = entry.data["api_key"] + "-replacement"
    api = AsyncMock()
    api.systems.return_value = []
    with (
        patch("custom_components.brewtools_cloud.config_flow.make_api", return_value=api),
        patch("custom_components.brewtools_cloud.make_api", return_value=api),
    ):
        form = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_REAUTH, "entry_id": entry.entry_id},
            data=entry.data,
        )
        result = await hass.config_entries.flow.async_configure(
            form["flow_id"], {"api_key": replacement}
        )
        await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert hass.config_entries.async_entries(DOMAIN) == [entry]
    assert entry.data["api_key"] == replacement


async def test_number_control_calls_api_and_updates_from_readback(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"api_key": object_token()},
        options={"control": {"123": {
            "enabled": True, "system_type": "fcs-fermentation",
            "temperature_min": 2, "temperature_max": 25,
            "pressure_min": 0, "pressure_max": 1,
        }}},
    )
    entry.add_to_hass(hass)
    api = AsyncMock()
    api.systems.return_value = [{"id": 123, "type": "fcs-fermentation"}]
    current = {
        "id": 123, "name": "Tank", "type": "fcs-fermentation", "online": True,
        "commands": ["temperature_setpoint"], "live": {"temperature_setpoint": 18},
    }
    api.system.side_effect = lambda _: {**current, "live": dict(current["live"])}

    async def confirm(*_):
        current["live"]["temperature_setpoint"] = 20
        return {"data": {"status": "confirmed"}}

    api.submit_command.return_value = {"data": {"id": 456, "status": "pending"}}
    api.command_status.side_effect = confirm
    with patch("custom_components.brewtools_cloud.make_api", return_value=api):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    registry = er.async_get(hass)
    number = registry.async_get_entity_id("number", DOMAIN, "123_control_temperature_setpoint")
    assert number is not None
    await hass.services.async_call(
        "number", "set_value", {"entity_id": number, "value": 21}, blocking=True
    )
    api.submit_command.assert_awaited_once_with(123, "temperature_setpoint", 21)
    assert float(hass.states.get(number).state) == 20
