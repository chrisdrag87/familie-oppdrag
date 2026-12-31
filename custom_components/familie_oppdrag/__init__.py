"""Familie-oppdrag: oppdrag, skjermtid og ukepenger med foreldregodkjenning."""
from __future__ import annotations

import logging
from datetime import timedelta
from pathlib import Path
from types import MappingProxyType

import voluptuous as vol

from homeassistant.components import frontend, panel_custom, persistent_notification
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.core import Event, HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from . import api
from .const import (
    CHILD_KEYS, CONF_BOARD, CONF_CHILD, CONF_FREE, CONF_KIND, CONF_LANGUAGE, CONF_NAME, CONF_OWN, CONF_SCREEN_TIME, DOMAIN, FIRST_CHILD, LEGACY_AUTOMATIC,
    LEGACY_FREE, LEGACY_SCREENS, STORAGE_KEY, STORAGE_VERSION, SUBENTRY_CHILD, SUBENTRY_SCREEN, VERSION,
)
from .control import restore
from .engine import EngineError
from .hub import Hub
from .language import NORWEGIAN, Translator, available, pick
from .manager import Manager

_LOGGER = logging.getLogger(__name__)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = ["binary_sensor", "switch"]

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
BOARD_URL = "familietavla"
STATIC_URL = "/familie_oppdrag_static"
PANEL_VERSION = VERSION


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
        await _run(call, "bonus", {"minutes": call.data["minutes"], "reason": call.data.get("reason", ""), "barn": call.data.get("child")})

    async def payout(call):
        await _run(call, "payout", {"barn": call.data.get("child")})

    async def reset(call):
        await _run(call, "reset", {"barn": call.data.get("child")})

    async def pin_reset(call: ServiceCall) -> None:
        mgr = _mgr(hass)
        mgr.pin.clear()
        await mgr.save_pin()

    async def message(call: ServiceCall) -> None:
        hub = hass.data.get(DOMAIN, {}).get("hub")
        if hub is None:
            raise HomeAssistantError("Familie-oppdrag er ikke satt opp.")
        try:
            await hub.write(call.data["message"], call.data.get("sender"), call.data["days"])
        except EngineError as err:
            raise HomeAssistantError(hub.mgr.tr(err.message)) from err

    hass.services.async_register(DOMAIN, "send_message", message, vol.Schema({
        vol.Required("message"): cv.string, vol.Optional("sender"): cv.string, vol.Optional("days", default=1): vol.All(vol.Coerce(int), vol.Range(min=1, max=30))}))

    async def chore(call: ServiceCall) -> None:
        hub = hass.data.get(DOMAIN, {}).get("hub")
        if hub is None:
            raise HomeAssistantError("Familie-oppdrag er ikke satt opp.")
        try:
            await hub.chore_ready(call.data["name"], call.data["ready"])
        except EngineError as err:
            raise HomeAssistantError(hub.mgr.tr(err.message)) from err

    hass.services.async_register(DOMAIN, "chore_ready", chore, vol.Schema({vol.Required("name"): cv.string, vol.Optional("ready", default=True): cv.boolean}))

    for name, fn, schema in (
        ("approve_task", approve, {vol.Required("sid"): cv.string}),
        ("reject_task", reject, {vol.Required("sid"): cv.string, vol.Optional("reason"): cv.string}),
        ("decide_carryover", carry, {vol.Required("rid"): cv.string, vol.Required("approve"): cv.boolean}),
        ("decide_book", book, {vol.Required("bid"): cv.string, vol.Required("approve"): cv.boolean,
                               vol.Optional("override"): cv.boolean}),
        ("grant_bonus", bonus, {vol.Required("minutes"): vol.All(vol.Coerce(int), vol.Range(min=5, max=120)),
                                vol.Optional("reason"): cv.string, vol.Optional("child"): cv.string}),
        ("mark_payout", payout, {vol.Optional("child"): cv.string}),
        ("reset_child", reset, {vol.Optional("child"): cv.string}),
        ("reset_pin", pin_reset, {}),
    ):
        async_register_admin_service(hass, DOMAIN, name, fn, vol.Schema(schema))
    return True


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Før 0.5.0 var det bare ett barn og faste skjermer, og alt lå i valgene. Nå er hvert barn og hver skjerm en underoppføring."""
    if entry.version > 2:
        return False
    if entry.version == 1:
        old = dict(entry.options)
        if not any(s.unique_id == FIRST_CHILD for s in entry.subentries.values()):
            name = old.get(CONF_CHILD) or "Barnet"
            data = {**{k: old[k] for k in CHILD_KEYS if k in old}, CONF_CHILD: name, CONF_SCREEN_TIME: True}
            child = ConfigSubentry(data=MappingProxyType(data), subentry_type=SUBENTRY_CHILD, title=name, unique_id=FIRST_CHILD)
            hass.config_entries.async_add_subentry(entry, child)
            devices = dr.async_get(hass)
            for device in dr.async_entries_for_config_entry(devices, entry.entry_id):  # sensorene følger med
                devices.async_update_device(
                    device.id, new_config_entry_id=entry.entry_id, new_config_subentry_id=child.subentry_id)
        stored = (await Store(hass, STORAGE_VERSION, STORAGE_KEY).async_load() or {}).get("settings") or {}
        devices = old.get("devices") or [*stored.get("devices", LEGACY_SCREENS), *(["appletv"] if "appletv" not in stored.get("devices", LEGACY_SCREENS) else [])]
        free = old.get("free_devices") or stored.get("free_devices") or LEGACY_FREE
        automatic = old.get("automatic_devices", LEGACY_AUTOMATIC)
        have = {s.unique_id for s in entry.subentries.values() if s.subentry_type == SUBENTRY_SCREEN}
        for key in devices:
            if key in LEGACY_SCREENS and key not in have:
                kind, name = LEGACY_SCREENS[key]
                # De som var merket automatisk, stoppes av familiens egen automasjon. Den skal få fortsette.
                data = {CONF_NAME: name, CONF_KIND: kind, CONF_FREE: key in free, CONF_OWN: key in automatic}
                hass.config_entries.async_add_subentry(entry, ConfigSubentry(
                    data=MappingProxyType(data), subentry_type=SUBENTRY_SCREEN, title=name, unique_id=key))
        gone = {*CHILD_KEYS, "devices", "free_devices", "automatic_devices"}
        hass.config_entries.async_update_entry(entry, version=2, options={k: v for k, v in old.items() if k not in gone})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    mgr = Manager(hass, entry)
    await mgr.async_load()
    hub = Hub(hass, entry, mgr)
    await hub.async_load()
    hass.data[DOMAIN]["manager"] = mgr
    hass.data[DOMAIN]["hub"] = hub
    entry.async_on_unload(mgr.start_screens())
    entry.async_on_unload(hub.close)

    async def _tick(now) -> None:
        await mgr.tick()
        await hub.tick()

    entry.async_on_unload(async_track_time_interval(hass, _tick, timedelta(seconds=30)))

    async def _on_action(event: Event) -> None:
        action = str(event.data.get("action", ""))
        if action.startswith("FO_SVAR_"):  # et svar skrevet i varselet om en beskjed
            try:
                await hub.reply(event.data.get("reply_text"), event.context.user_id)
            except EngineError as err:
                _LOGGER.warning("Svaret kom ikke på tavla: %s", err.message)
            return
        if action.startswith("FO_KJOR_"):  # «Jeg kjører», trykket i varselet
            try:
                await hub.take_trip(action[8:], event.context.user_id)
            except EngineError as err:
                _LOGGER.warning("Turen ble ikke tatt: %s", err.message)
            return
        if action.startswith("FO_DRAR_"):
            await hub.drives(action[8:])
            return
        if action.startswith("FO_GATT_"):
            await hub.left(action[8:])
            return
        if action == "FO_KOKK_10":
            await hub.cook_later()
            return
        if action.startswith(("FO_HUS_", "FO_HUN_")):  # maskinen er ferdig: legg ut oppdraget, eller ikke nå
            uid = event.context.user_id
            if uid is None or await mgr.is_parent(uid):
                await hub.answer(action[7:], action.startswith("FO_HUS_"))
            return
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
        module_url=f"{STATIC_URL}/panel.js?v={PANEL_VERSION}", sidebar_title=mgr.tr("Foreldre"),
        sidebar_icon="mdi:account-star", require_admin=False, config={}, embed_iframe=False)
    entry.async_on_unload(lambda: frontend.async_remove_panel(hass, PANEL_URL))
    if entry.options.get(CONF_BOARD, False):
        frontend.async_register_built_in_panel(
            hass, "iframe", sidebar_title=mgr.tr("Familien"), sidebar_icon="mdi:home-heart", frontend_url_path=BOARD_URL,
            config={"url": f"{STATIC_URL}/tavle.html?v={PANEL_VERSION}"}, require_admin=False, update=True)
        entry.async_on_unload(lambda: frontend.async_remove_panel(hass, BOARD_URL))
    # Barnesiden som panel i HA, ett per barn. Siden bruker innloggingen, og kan bare melde oppdrag
    # og starte eller stoppe skjermtid. Adressen er barnets navn, for eksempel /alex.
    for kid in mgr.kids.values():
        url = kid.slug
        if url in hass.data.get("frontend_panels", {}):  # aldri overta en annen side i menyen
            url = f"barn-{url}"
        if url in hass.data.get("frontend_panels", {}):  # to barn med samme navn
            url = f"barn-{kid.key.lower()}"
        frontend.async_register_built_in_panel(
            hass, "iframe", sidebar_title=kid.name, sidebar_icon="mdi:gamepad-variant", frontend_url_path=url,
            config={"url": f"{STATIC_URL}/barn.html?v={PANEL_VERSION}&barn={kid.key}"}, require_admin=False, update=True)
        entry.async_on_unload(lambda url=url: frontend.async_remove_panel(hass, url))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    hub = hass.data.get(DOMAIN, {}).get("hub")
    if hub and hub.quiet:  # valget ble gjort på tavla, som alt bruker det
        hub.quiet = False
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def _tell_locked(hass: HomeAssistant, entry: ConfigEntry, left: list[dict]) -> None:
    """Konsollen kan bli stående låst når integrasjonen er borte. Få foreldre ser i loggen, så de får beskjed i Home Assistant."""
    config, known = hass.config, await hass.async_add_executor_job(available)
    tr = await hass.async_add_executor_job(
        Translator, pick(entry.options.get(CONF_LANGUAGE, NORWEGIAN), config.language, known), config.currency or "NOK", config.country or "")
    devices = dr.async_get(hass)
    names = [(d.name_by_user or d.name) if (d := devices.async_get(old["device"])) else None for old in left]
    persistent_notification.async_create(
        hass, tr("Nintendo svarte ikke da Familie-oppdrag ble fjernet, så {0} kan fortsatt være låst. Åpne foreldreappen til Nintendo, og sett grensen dere vil ha der.")
        .replace("{0}", ", ".join(dict.fromkeys(n or "Nintendo Switch" for n in names))),
        tr("Sjekk grensen på Switch"), f"{DOMAIN}_switch")


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Integrasjonen fjernes: Switch-ene får tilbake grensen foreldrene hadde. Resten av dataene blir liggende, som før."""
    store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    data = await store.async_load() or {}
    left = {k: old for k, old in (data.get("before") or {}).items() if not await restore(hass, old)}
    if left:
        _LOGGER.warning("Switch svarte ikke, så grensen ble ikke satt tilbake. Endre den i appen til Nintendo")
        await _tell_locked(hass, entry, list(left.values()))
    if data.get("before"):
        await store.async_save({**data, "before": left})


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop("manager", None)
        hass.data[DOMAIN].pop("hub", None)
    return ok
