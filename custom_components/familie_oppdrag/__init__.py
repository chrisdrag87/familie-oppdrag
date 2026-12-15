"""Familie-oppdrag: oppdrag, skjermtid og ukepenger med foreldregodkjenning."""
from __future__ import annotations

import logging
from datetime import timedelta

import voluptuous as vol

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.typing import ConfigType

from . import api
from .const import DOMAIN
from .engine import EngineError
from .manager import Manager

_LOGGER = logging.getLogger(__name__)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = ["binary_sensor"]

# Handlingsknapper i varslene på foreldrenes telefon: prefiks -> (handling, parameter)
ACTION_MAP = {
    "FO_OK_": ("approve", lambda i: {"sid": i}),
    "FO_NO_": ("reject", lambda i: {"sid": i, "reason": "Ikke ferdig"}),
    "FO_COK_": ("carry_decide", lambda i: {"rid": i, "approve": True}),
    "FO_CNO_": ("carry_decide", lambda i: {"rid": i, "approve": False}),
    "FO_BOK_": ("book_decide", lambda i: {"bid": i, "approve": True, "override": True}),
    "FO_BNO_": ("book_decide", lambda i: {"bid": i, "approve": False}),
}


def _mgr(hass: HomeAssistant) -> Manager:
    mgr = hass.data.get(DOMAIN, {}).get("manager")
    if mgr is None:
        raise HomeAssistantError("Familie-oppdrag er ikke satt opp ennå.")
    return mgr


PANEL_URL = "familie-oppdrag"
CHILD_PANEL_URL = "isak"
STATIC_URL = "/familie_oppdrag_static"
PANEL_VERSION = "0.1.12"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    hass.data.setdefault(DOMAIN, {})
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)])
    api.register_views(hass)
    api.register_websocket(hass)

    async def _run(call: ServiceCall, action: str, data: dict) -> None:
        try:
            await api.parent_action(_mgr(hass), action, data, call.context.user_id)
        except EngineError as err:
            raise HomeAssistantError(err.message) from err

    async def approve(call):
        await _run(call, "approve", {"sid": call.data["sid"]})

    async def reject(call):
        await _run(call, "reject", {"sid": call.data["sid"], "reason": call.data.get("reason", "")})

    async def carry(call):
        await _run(call, "carry_decide", {"rid": call.data["rid"], "approve": call.data["approve"]})

    async def book(call):
        await _run(call, "book_decide", {"bid": call.data["bid"], "approve": call.data["approve"],
                                         "override": call.data.get("override", False)})

    async def bonus(call):
        await _run(call, "bonus", {"minutes": call.data["minutes"], "reason": call.data.get("reason", "")})

    async def payout(call):
        await _run(call, "payout", {})

    async def reset(call):
        await _run(call, "reset", {})

    async def token_create(call: ServiceCall) -> ServiceResponse:
        mgr = _mgr(hass)
        token = mgr.create_token(call.data["name"])
        await mgr.save_tokens()
        return {"token": token, "note": "Vises bare én gang. Legg den inn på barnets enhet."}

    async def pairing_create(call: ServiceCall) -> ServiceResponse:
        return _mgr(hass).create_pairing(call.data["name"])

    async def token_revoke(call: ServiceCall) -> None:
        mgr = _mgr(hass)
        for t in mgr.tokens:
            if t["id"] == call.data["id"]:
                t["revoked"] = True
        await mgr.save_tokens()

    for name, fn, schema in (
        ("approve_task", approve, {vol.Required("sid"): cv.string}),
        ("reject_task", reject, {vol.Required("sid"): cv.string, vol.Optional("reason"): cv.string}),
        ("decide_carryover", carry, {vol.Required("rid"): cv.string, vol.Required("approve"): cv.boolean}),
        ("decide_book", book, {vol.Required("bid"): cv.string, vol.Required("approve"): cv.boolean,
                               vol.Optional("override"): cv.boolean}),
        ("grant_bonus", bonus, {vol.Required("minutes"): vol.All(vol.Coerce(int), vol.Range(min=5, max=120)),
                                vol.Optional("reason"): cv.string}),
        ("mark_payout", payout, {}),
        ("reset_child", reset, {}),
        ("revoke_child_token", token_revoke, {vol.Required("id"): cv.string}),
    ):
        async_register_admin_service(hass, DOMAIN, name, fn, vol.Schema(schema))
    async_register_admin_service(hass, DOMAIN, "create_pairing_code", pairing_create,
                                 vol.Schema({vol.Required("name"): cv.string}),
                                 supports_response=SupportsResponse.ONLY)
    async_register_admin_service(hass, DOMAIN, "create_child_token", token_create,
                                 vol.Schema({vol.Required("name"): cv.string}),
                                 supports_response=SupportsResponse.ONLY)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mgr = Manager(hass, dict(entry.options))
    await mgr.async_load()
    hass.data[DOMAIN]["manager"] = mgr

    async def _tick(now) -> None:
        await mgr.act(lambda e, n: e.tick(n))
        await mgr.check_warnings()

    entry.async_on_unload(async_track_time_interval(hass, _tick, timedelta(seconds=30)))

    async def _on_action(event: Event) -> None:
        action = str(event.data.get("action", ""))
        for prefix, (name, params) in ACTION_MAP.items():
            if action.startswith(prefix):
                uid = event.context.user_id
                _LOGGER.info("Varselhandling mottatt: %s (bruker-id %s)", prefix.strip("_"), uid)
                # Varselknapper kommer bare fra foreldrenes registrerte telefoner.
                # Er brukeren kjent, må hun/han være forelder. Ukjent bruker godtas (se README).
                if uid is not None and not await mgr.is_parent(uid):
                    _LOGGER.warning("Avviste varselhandling fra ikke-forelder")
                    return
                try:
                    await api.parent_action(mgr, name, params(action[len(prefix):]), uid)
                    _LOGGER.info("Varselhandling utført: %s", prefix.strip("_"))
                except EngineError as err:
                    _LOGGER.warning("Varselhandling avvist av reglene: %s", err.message)
                return

    entry.async_on_unload(hass.bus.async_listen("mobile_app_notification_action", _on_action))

    # Foreldrepanel i sidemenyen. Tilgangen styres av websocket-kommandoene (foreldre/admin), ikke av menyen.
    await panel_custom.async_register_panel(
        hass, webcomponent_name="familie-oppdrag-panel", frontend_url_path=PANEL_URL,
        module_url=f"{STATIC_URL}/panel.js?v={PANEL_VERSION}", sidebar_title="Oppdrag",
        sidebar_icon="mdi:star-circle", require_admin=False, config={}, embed_iframe=False)
    entry.async_on_unload(lambda: frontend.async_remove_panel(hass, PANEL_URL))
    # Barnesiden som panel i HA (for barnets telefon/Companion-appen). Selve siden er offentlig og har ingen hemmeligheter;
    # barnet må koble enheten med en engangskode fra foreldrepanelet før noe virker.
    frontend.async_register_built_in_panel(
        hass, "iframe", sidebar_title=hass.data[DOMAIN]["manager"].child_name, sidebar_icon="mdi:gamepad-variant",
        frontend_url_path=CHILD_PANEL_URL, config={"url": f"{STATIC_URL}/barn.html?v={PANEL_VERSION}"},
        require_admin=False, update=True)
    entry.async_on_unload(lambda: frontend.async_remove_panel(hass, CHILD_PANEL_URL))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop("manager", None)
    return ok
