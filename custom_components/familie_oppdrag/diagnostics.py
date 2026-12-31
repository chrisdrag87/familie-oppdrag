"""Feilrapporten som lastes ned fra integrasjonen i Home Assistant."""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from . import report
from .const import CONF_BOARD, CONF_CALENDARS, CONF_LANGUAGE, CONF_NOTIFY, CONF_PARENTS, CONF_PRIVATE, CONF_SHOPPING, CONF_WASTE, CONF_WASTE_SENSORS, CONF_WEATHER, DOMAIN, RULE_KEYS, VERSION


def _many(value: Any) -> int:
    return len([x for x in (value.split(",") if isinstance(value, str) else value or []) if str(x).strip()])


def _found(hass: HomeAssistant, entity: str | None) -> str | None:
    """«ok», «borte» eller «utilgjengelig». Aldri navnet."""
    if not entity:
        return None
    state = hass.states.get(entity)
    return "borte" if state is None else state.state if state.state in ("unavailable", "unknown") else "ok"


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    mgr, hub, o = hass.data[DOMAIN]["manager"], hass.data[DOMAIN]["hub"], entry.options
    phones = [e.data for e in hass.config_entries.async_entries("mobile_app")]
    return {
        "version": VERSION, "country": hass.config.country, "language": {"home_assistant": hass.config.language, "chosen": o.get(CONF_LANGUAGE)},
        "options": {
            "board": o.get(CONF_BOARD), "parents": _many(o.get(CONF_PARENTS)), "notify": _many(o.get(CONF_NOTIFY)),
            "calendars": [_found(hass, e) for e in o.get(CONF_CALENDARS) or []], "private_calendars": _many(o.get(CONF_PRIVATE)), "waste_calendars": [_found(hass, e) for e in o.get(CONF_WASTE) or []], "waste_sensors": [_found(hass, e) for e in o.get(CONF_WASTE_SENSORS) or []],
            "weather": _found(hass, o.get(CONF_WEATHER)), "shopping_list": _found(hass, o.get(CONF_SHOPPING)),
        },
        "pin": mgr.pin.has_pin,
        "children": [{"tasks": len(k.engine.tasks), "events": len(k.engine.events), "phone": bool(mgr.child_phones(k)), "rules": {x: k.options[x] for x in RULE_KEYS if x in k.options}} for k in mgr.kids.values()],
        "screens": [{"kind": s.kind, "level": s.level} for s in mgr.screens.values()],
        "phones": [{"system": p.get("os_name"), "version": p.get("os_version"), "app": p.get("app_version")} for p in phones],
        "board": report.board(hub.board), "problems": report.problems(list(hub.problems)),
    }
