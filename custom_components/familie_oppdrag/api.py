"""Barne-API (smalt, uten innlogging hjemme) og foreldre-kommandoer (innlogget Home Assistant-bruker + PIN)."""
from __future__ import annotations

import logging
from http import HTTPStatus
from ipaddress import ip_address
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.http import KEY_AUTHENTICATED, HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.network import is_cloud_connection
from homeassistant.util import dt as dt_util
from homeassistant.util.network import is_local

from .const import DOMAIN
from .engine import EngineError
from .pin import make_record, valid_format

_LOGGER = logging.getLogger(__name__)
BASE = "/api/familie_oppdrag/barn"


def get_manager(hass: HomeAssistant):
    return hass.data.get(DOMAIN, {}).get("manager")


# ---------------------------------------------------------------- barne-API
def from_home(hass: HomeAssistant, request) -> bool:
    """Kommer forespørselen fra nettverket hjemme? Er det uklart, er svaret nei."""
    if is_cloud_connection(hass):
        return False
    try:
        return is_local(ip_address(request.remote or ""))
    except ValueError:
        return False


class BarnView(HomeAssistantView):
    """Ingen innlogging hjemme, men utenfra må man være logget inn i Home Assistant. Barnesiden kan bare melde oppdrag, starte/stoppe økter,
    be om sparing og melde bøker. Den kan aldri godkjenne noe eller endre saldo.
    """

    requires_auth = False
    cors_allowed = False

    def __init__(self, hass: HomeAssistant, path: str, method: str, fn):
        self.hass = hass
        self.url = f"{BASE}/{path}"
        self.name = f"api:familie_oppdrag:barn:{path.replace('/', ':')}"
        self._fn = fn
        setattr(self, method, self._handle)

    async def _handle(self, request):
        if not request.get(KEY_AUTHENTICATED) and not from_home(self.hass, request):
            return self.json({"code": "logg_inn", "message": "Utenfor hjemmet må du åpne siden i Home Assistant."}, HTTPStatus.UNAUTHORIZED)
        mgr = get_manager(self.hass)
        if mgr is None:
            return self.json({"code": "ikke_klar", "message": "Systemet er ikke klart ennå."}, HTTPStatus.SERVICE_UNAVAILABLE)
        body: dict[str, Any] = {}
        if request.method == "POST":
            try:
                body = await request.json()
                if not isinstance(body, dict):
                    raise ValueError
            except ValueError:
                return self.json({"code": "ugyldig", "message": "Ugyldig forespørsel."}, HTTPStatus.BAD_REQUEST)
        try:
            return self.json(await self._fn(mgr, mgr.kid(request.query.get("barn")), body))
        except EngineError as err:
            return self.json({"code": err.code, "message": err.message}, HTTPStatus.BAD_REQUEST)
        except (KeyError, TypeError, ValueError):
            return self.json({"code": "ugyldig", "message": "Ugyldig forespørsel."}, HTTPStatus.BAD_REQUEST)


async def _state(mgr, kid, body):
    snap = mgr.snapshot(kid)
    snap["history"] = kid.history(40)
    return snap


async def _submit(mgr, kid, body):
    sid = str(body["sid"])[:40]
    owner = mgr.owner("subs", sid)
    if owner is not kid and owner.owns(dt_util.utcnow(), "subs", sid):
        raise EngineError("ugyldig", "Prøv en gang til.")  # nummeret er brukt av et annet barn
    await mgr.act(kid, lambda e, now: e.submit_task(now, sid, str(body["task_id"]), str(body.get("message", ""))))
    return await _state(mgr, kid, {})


async def _session_start(mgr, kid, body):
    await mgr.act(kid, lambda e, now: e.start_session(now, str(body["device"]), int(body["minutes"])))
    return await _state(mgr, kid, {})


async def _session_stop(mgr, kid, body):
    await mgr.act(kid, lambda e, now: e.stop_session(now, "barn"))
    return await _state(mgr, kid, {})


async def _carry(mgr, kid, body):
    await mgr.act(kid, lambda e, now: e.request_carryover(now, int(body["minutes"])))
    return await _state(mgr, kid, {})


async def _book(mgr, kid, body):
    await mgr.act(kid, lambda e, now: e.submit_book(now, str(body["title"])))
    return await _state(mgr, kid, {})


def register_views(hass: HomeAssistant) -> None:
    for path, method, fn in (
        ("state", "get", _state), ("submit", "post", _submit),
        ("session/start", "post", _session_start), ("session/stop", "post", _session_stop),
        ("carry", "post", _carry), ("book", "post", _book),
    ):
        hass.http.register_view(BarnView(hass, path, method, fn))


# ------------------------------------------------- foreldre: handlinger (delt av ws og tjenester)
async def parent_action(mgr, name: str, data: dict, user_id: str | None) -> Any:
    """Utfør en forelder-handling. Kaster EngineError ved regelbrudd.

    Oppdrag, bøker og sparing finner selv barnet de hører til. Resten gjelder barnet i data["barn"].
    """
    who = await mgr.user_name(user_id)
    if name in ("approve", "reject"):
        kid = mgr.owner("subs", data["sid"])
        if name == "approve":
            return await mgr.act(kid, lambda e, now: e.approve_task(now, data["sid"], who))
        return await mgr.act(kid, lambda e, now: e.reject_task(now, data["sid"], who, data.get("reason", "")))
    if name == "adult":
        screen = mgr.screens.get(data["screen"])
        if not screen or not screen.controlled:
            raise EngineError("ukjent_skjerm", "Denne skjermen styres ikke av integrasjonen.")
        return await screen.set_adult(bool(data["on"]))
    if name == "carry_decide":
        return await mgr.act(mgr.owner("carries", data["rid"]), lambda e, now: e.decide_carryover(now, data["rid"], who, bool(data["approve"])))
    if name == "book_decide":
        return await mgr.act(mgr.owner("books", data["bid"]), lambda e, now: e.decide_book(
            now, data["bid"], who, bool(data["approve"]), bool(data.get("override", False))))
    kid = mgr.kid_for(data.get("barn"))
    if name == "bonus":
        return await mgr.act(kid, lambda e, now: e.grant_bonus(now, int(data["minutes"]), data.get("reason", ""), who))
    if name == "payout":
        return await mgr.act(kid, lambda e, now: e.mark_payout(now, who))
    if name == "reset":
        return await mgr.act(kid, lambda e, now: e.reset_all(now, who))
    if name == "task_save":
        return await mgr.act(kid, lambda e, now: e.upsert_task(now, data["task"], who))
    if name == "task_delete":
        return await mgr.act(kid, lambda e, now: e.delete_task(now, data["id_oppdrag"], who))
    raise EngineError("ukjent_handling", "Ukjent handling.")


def _ws_guard(needs_pin: bool = True):
    """Foreldre-kommandoer krever at brukeren er forelder (eller admin) og, med needs_pin, at PIN er tastet inn."""
    def deco(fn):
        async def wrapper(hass, connection, msg):
            mgr = get_manager(hass)
            if mgr is None:
                connection.send_error(msg["id"], "ikke_klar", "Systemet er ikke klart ennå.")
                return
            uid = connection.user.id
            if not (connection.user.is_admin or await mgr.is_parent(uid)):
                connection.send_error(msg["id"], "ingen_tilgang", "Bare foreldre kan gjøre dette.")
                return
            if needs_pin and not mgr.pin.is_unlocked(uid):
                connection.send_error(msg["id"], "pin_kreves", "Skriv inn PIN for å åpne Oppdrag.")
                return
            try:
                result = await fn(hass, mgr, uid, msg)
            except EngineError as err:
                connection.send_error(msg["id"], err.code, err.message)
                return
            if needs_pin and msg.get("type") != "familie_oppdrag/state":
                mgr.pin.touch(uid)  # bare handlinger forlenger opplåsingen, ikke automatisk henting
            connection.send_result(msg["id"], result)
        return wrapper
    return deco


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/state", vol.Optional("barn"): str})
@websocket_api.async_response
@_ws_guard()
async def ws_state(hass, mgr, uid, msg):
    kid = mgr.kids.get(msg.get("barn")) or mgr.kid()
    snap = mgr.snapshot(kid)
    snap["history"] = kid.history(80)
    snap["all_tasks"] = list(kid.engine.tasks.values())
    snap["waiting"] = mgr.waiting()
    snap["is_admin"] = (await hass.auth.async_get_user(uid)).is_admin
    return snap


def _simple(name: str, schema: dict, action: str):
    @websocket_api.websocket_command({vol.Required("type"): f"familie_oppdrag/{name}", vol.Optional("barn"): str, **schema})
    @websocket_api.async_response
    @_ws_guard()
    async def handler(hass, mgr, uid, msg):
        await parent_action(mgr, action, msg, uid)
        return {"ok": True}
    handler.__name__ = f"ws_{name}"
    return handler


WS_SIMPLE = [
    _simple("approve", {vol.Required("sid"): str}, "approve"),
    _simple("reject", {vol.Required("sid"): str, vol.Optional("reason", default=""): str}, "reject"),
    _simple("carry_decide", {vol.Required("rid"): str, vol.Required("approve"): bool}, "carry_decide"),
    _simple("book_decide", {vol.Required("bid"): str, vol.Required("approve"): bool, vol.Optional("override", default=False): bool}, "book_decide"),
    _simple("bonus", {vol.Required("minutes"): int, vol.Optional("reason", default=""): str}, "bonus"),
    _simple("adult", {vol.Required("screen"): str, vol.Required("on"): bool}, "adult"),
    _simple("payout", {}, "payout"),
    _simple("reset", {}, "reset"),
    _simple("task_save", {vol.Required("task"): dict}, "task_save"),
    _simple("task_delete", {vol.Required("id_oppdrag"): str}, "task_delete"),
]


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/pin_status"})
@websocket_api.async_response
@_ws_guard(needs_pin=False)
async def ws_pin_status(hass, mgr, uid, msg):
    return {"has_pin": mgr.pin.has_pin, "unlocked": mgr.pin.is_unlocked(uid)}


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/pin_setup", vol.Required("pin"): str})
@websocket_api.async_response
@_ws_guard(needs_pin=False)
async def ws_pin_setup(hass, mgr, uid, msg):
    if mgr.pin.has_pin:
        raise EngineError("pin_finnes", "Det finnes allerede en PIN.")
    if not valid_format(msg["pin"]):
        raise EngineError("ugyldig_pin", "PIN må være 4 til 8 siffer.")
    mgr.pin.set_record(await hass.async_add_executor_job(make_record, msg["pin"]))
    await mgr.save_pin()
    mgr.pin.unlock(uid)
    return {"ok": True}


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/pin_unlock", vol.Required("pin"): str})
@websocket_api.async_response
@_ws_guard(needs_pin=False)
async def ws_pin_unlock(hass, mgr, uid, msg):
    res = await hass.async_add_executor_job(mgr.pin.attempt, uid, msg["pin"])
    if res == "ok":
        return {"ok": True}
    if res == "ingen_pin":
        raise EngineError("ingen_pin", "Det er ikke satt noen PIN ennå.")
    if res == "last":
        raise EngineError("last", "For mange forsøk. Vent ti minutter og prøv igjen.")
    raise EngineError("feil_pin", "Feil PIN.")


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/pin_lock"})
@websocket_api.async_response
@_ws_guard(needs_pin=False)
async def ws_pin_lock(hass, mgr, uid, msg):
    mgr.pin.lock(uid)
    return {"ok": True}


def register_websocket(hass: HomeAssistant) -> None:
    for cmd in [ws_pin_status, ws_pin_setup, ws_pin_unlock, ws_pin_lock, ws_state, *WS_SIMPLE]:
        websocket_api.async_register_command(hass, cmd)
