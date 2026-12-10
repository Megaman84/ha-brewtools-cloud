"""Home Assistant actions used by the DEPHI batch dashboard."""

import json

import probatio

from homeassistant.components.conversation import ConversationEntityFeature
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers import config_validation as cv, service

from .api import ApiError
from .batch_data import archive_page, batch_details, batch_history, notes_list
from .const import DOMAIN
from .fermentation import summarize
from .models import System


def fail(reason):
    return ServiceValidationError(translation_domain=DOMAIN, translation_key=reason)


@callback
def async_setup_services(hass):
    """Register actions once and resolve the loaded entry for every call."""

    def register(name, fields, handler):
        async def dispatch(call):
            user = await hass.auth.async_get_user(call.context.user_id) if call.context.user_id else None
            if user is None or not user.is_admin:
                raise Unauthorized()
            entry = service.async_get_config_entry(hass, DOMAIN, call.data[ATTR_CONFIG_ENTRY_ID])
            try:
                return await handler(entry.runtime_data, call.data, call.context)
            except ApiError as err:
                reason = {
                    401: "invalid_auth", 403: "permission_denied",
                    404: "batch_not_found", 422: "invalid_value", 429: "rate_limited",
                }.get(err.status, "cannot_connect")
                if err.status == 401:
                    entry.async_start_reauth(hass)
                raise fail(reason) from None

        hass.services.async_register(
            DOMAIN, name, dispatch,
            schema=probatio.Schema({probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string, **fields}),
            supports_response=SupportsResponse.ONLY,
        )

    async def list_batches(coordinator, data, _context):
        page = data["page"]
        return archive_page(await coordinator.api.batches(page), page)

    async def get_batch(coordinator, data, _context):
        return batch_details(await coordinator.api.batch(data["batch_id"]))

    def target(coordinator, data):
        system_id, batch_id = data.get("system_id"), data.get("batch_id")
        if (system_id is None) == (batch_id is None):
            raise fail("batch_target")
        if system_id is not None and system_id not in coordinator.data:
            raise fail("batch_not_found")
        return {"system_id": system_id, "batch_id": batch_id}

    async def get_history(coordinator, data, _context):
        selected = target(coordinator, data)
        return batch_history(
            await coordinator.api.history(**selected), active=selected["system_id"] is not None
        )

    async def get_notes(coordinator, data, _context):
        return {"notes": notes_list(await coordinator.api.notes(**target(coordinator, data)))}

    async def add_note(coordinator, data, _context):
        selected = target(coordinator, data)
        if selected["system_id"] is not None:
            current = System.parse(await coordinator.api.system(selected["system_id"]))
            if current is None or current.value("batch.id") != data.get("run_id"):
                raise fail("batch_changed")
        text = data["text"].strip()
        if not text:
            raise fail("invalid_value")
        try:
            result = await coordinator.api.add_note(text, **selected)
        except ApiError as err:
            if err.status is None or err.status >= 500:
                raise fail("note_unconfirmed") from None
            raise
        try:
            note = notes_list({"data": [result.get("data")]})[0]
        except ApiError:
            raise fail("note_unconfirmed") from None
        return {"note": note}

    async def analyze(coordinator, data, context):
        system_id = data["system_id"]
        target(coordinator, {"system_id": system_id})
        system = System.parse(await coordinator.api.system(system_id))
        if system is None or system.type != "fcs-fermentation" or system.value("batch.id") is None:
            raise fail("batch_not_found")
        result = await coordinator.api.history(system_id=system_id)
        run = batch_history(result, active=True)["runs"][0]
        if run.get("run_id") != system.value("batch.id"):
            raise fail("batch_changed")
        analysis = summarize(run, system, data.get("original_gravity"))
        agent_id = data.get("agent_id")
        if not agent_id:
            return {"analysis": analysis}
        agent = hass.states.get(agent_id)
        # ConversationEntityFeature.CONTROL is bit 1. Do not involve a control-capable agent.
        if (agent is None or not agent_id.startswith("conversation.")
                or agent.state == "unavailable" or agent.attributes.get("supported_features", 0) & ConversationEntityFeature.CONTROL):
            raise fail("analysis_agent")
        prompt = (
            "Schreibe eine kurze, vorsichtige Zusammenfassung auf Deutsch für eine Brauerei. "
            "Nutze ausschließlich folgende zusammengefasste Messwerte. null bedeutet nicht bekannt. "
            "Erkläre die Aussagegrenzen. Stabiler Messwert ist kein Nachweis für abgeschlossene Gärung. "
            "Keine Geräteaktionen, keine Werkzeugaufrufe und keine automatische Prozessentscheidung. "
            "Messwerte: " + json.dumps(analysis, ensure_ascii=False)
        )
        reply = await hass.services.async_call(
            "conversation", "process", {"agent_id": agent_id, "text": prompt, "language": "de"},
            blocking=True, return_response=True, context=context,
        )
        response = (reply or {}).get("response", {})
        narrative = response.get("speech", {}).get("plain", {}).get("speech")
        if response.get("response_type") == "error" or not isinstance(narrative, str) or not narrative.strip():
            raise fail("analysis_agent")
        return {"analysis": analysis, "summary": narrative[:3000]}

    lookup = {
        probatio.Optional("system_id"): cv.positive_int,
        probatio.Optional("batch_id"): cv.positive_int,
    }
    register("list_batches", {probatio.Optional("page", default=1): probatio.All(
        cv.positive_int, probatio.Range(min=1)
    )}, list_batches)
    register("get_batch", {probatio.Required("batch_id"): cv.positive_int}, get_batch)
    register("get_batch_notes", lookup, get_notes)
    register("get_batch_history", lookup, get_history)
    register("add_batch_note", {
        **lookup, probatio.Optional("run_id"): cv.positive_int,
        probatio.Required("text"): probatio.All(cv.string, probatio.Length(min=1, max=2000)),
    }, add_note)


    register("analyze_fermentation", {
        probatio.Required("system_id"): cv.positive_int,
        probatio.Optional("original_gravity"): probatio.All(probatio.Coerce(float), probatio.Range(min=1.0, max=1.2)),
        probatio.Optional("agent_id"): cv.entity_id,
    }, analyze)
