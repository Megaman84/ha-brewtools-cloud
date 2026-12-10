"""Diagnostics use an allowlist and exclude the token and cloud payloads."""


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    return {
        "api_key": "**REDACTED**",
        "intervals": coordinator.intervals,
        "refresh_success": coordinator.last_update_success,
        "systems": [
            {"type": system.type, "online": system.value("online")}
            for system in (coordinator.data or {}).values()
        ],
    }

