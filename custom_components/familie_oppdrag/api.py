"""Barne-API (smalt, med enhetsnøkkel) og foreldre-kommandoer (innlogget Home Assistant-bruker)."""
from __future__ import annotations

import asyncio
import logging
from http import HTTPStatus
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN, TOKEN_HEADER
from .engine import EngineError

_LOGGER = logging.getLogger(__name__)
BASE = "/api/familie_oppdrag/barn"


def get_manager(hass: HomeAssistant):
    return hass.data.get(DOMAIN, {}).get("manager")


# ---------------------------------------------------------------- barne-API
class BarnView(HomeAssistantView):
    """Ingen Home Assistant-innlogging. All tilgang går via en tilbakekallbar enhetsnøkkel.

    Nøkkelen sendes i headeren X-Familie-Token, ikke Authorization, siden Home Assistant
    tolker Authorization som sin egen innlogging.
    """

    requires_auth = False
    cors_allowed = False

    def __init__(self, hass: HomeAssistant, path: str, method: str, fn, auth: bool = True):
        self.hass = hass
        self._auth = auth
        self.url = f"{BASE}/{path}"
        self.name = f"api:familie_oppdrag:barn:{path.replace('/', ':')}"
        self._fn = fn
        setattr(self, method, self._handle)

    async def _handle(self, request):
        mgr = get_manager(self.hass)
        if mgr is None:
            return self.json({"code": "ikke_klar", "message": "Systemet er ikke klart ennå."}, HTTPStatus.SERVICE_UNAVAILABLE)
        if self._auth and mgr.verify_token(request.headers.get(TOKEN_HEADER)) is None:
            await asyncio.sleep(1)  # bremser gjetting
            return self.json({"code": "ingen_tilgang", "message": "Denne enheten har ikke tilgang."}, HTTPStatus.UNAUTHORIZED)
        body: dict[str, Any] = {}
        if request.method == "POST":
            try:
                body = await request.json()
                if not isinstance(body, dict):
                    raise ValueError
            except ValueError:
                return self.json({"code": "ugyldig", "message": "Ugyldig forespørsel."}, HTTPStatus.BAD_REQUEST)
        try:
            return self.json(await self._fn(mgr, body))
        except EngineError as err:
            return self.json({"code": err.code, "message": err.message}, HTTPStatus.BAD_REQUEST)
        except (KeyError, TypeError, ValueError):
            return self.json({"code": "ugyldig", "message": "Ugyldig forespørsel."}, HTTPStatus.BAD_REQUEST)


async def _state(mgr, body):
    snap = mgr.snapshot()
    snap["history"] = mgr.history(40)
    return snap


async def _submit(mgr, body):
    sid = str(body["sid"])[:40]
    await mgr.act(lambda e, now: e.submit_task(now, sid, str(body["task_id"]), str(body.get("message", ""))))
    return await _state(mgr, {})


async def _session_start(mgr, body):
    await mgr.act(lambda e, now: e.start_session(now, str(body["device"]), int(body["minutes"])))
    return await _state(mgr, {})


async def _session_stop(mgr, body):
    await mgr.act(lambda e, now: e.stop_session(now, "barn"))
    return await _state(mgr, {})


async def _pair(mgr, body):
    token = mgr.redeem_pairing(str(body["code"]))
    if token is None:
        await asyncio.sleep(1)
        raise EngineError("feil_kode", "Koden stemmer ikke, eller den har gått ut.")
    await mgr.save_tokens()
    return {"token": token}


async def _carry(mgr, body):
    await mgr.act(lambda e, now: e.request_carryover(now, int(body["minutes"])))
    return await _state(mgr, {})


async def _book(mgr, body):
    await mgr.act(lambda e, now: e.submit_book(now, str(body["title"])))
    return await _state(mgr, {})


def register_views(hass: HomeAssistant) -> None:
    for path, method, fn in (
        ("state", "get", _state), ("submit", "post", _submit),
        ("session/start", "post", _session_start), ("session/stop", "post", _session_stop),
        ("carry", "post", _carry), ("book", "post", _book),
    ):
        hass.http.register_view(BarnView(hass, path, method, fn))
    hass.http.register_view(BarnView(hass, "pair", "post", _pair, auth=False))


# ------------------------------------------------- foreldre: handlinger (delt av ws og tjenester)
async def parent_action(mgr, name: str, data: dict, user_id: str | None) -> Any:
    """Utfør en forelder-handling. Kaster EngineError ved regelbrudd."""
    who = await mgr.user_name(user_id)
    if name == "approve":
        return await mgr.act(lambda e, now: e.approve_task(now, data["sid"], who))
    if name == "reject":
        return await mgr.act(lambda e, now: e.reject_task(now, data["sid"], who, data.get("reason", "")))
    if name == "carry_decide":
        return await mgr.act(lambda e, now: e.decide_carryover(now, data["rid"], who, bool(data["approve"])))
    if name == "book_decide":
        return await mgr.act(lambda e, now: e.decide_book(now, data["bid"], who, bool(data["approve"]), bool(data.get("override", False))))
    if name == "bonus":
        return await mgr.act(lambda e, now: e.grant_bonus(now, int(data["minutes"]), data.get("reason", ""), who))
    if name == "payout":
        return await mgr.act(lambda e, now: e.mark_payout(now, who))
    if name == "reset":
        return await mgr.act(lambda e, now: e.reset_all(now, who))
    if name == "task_save":
        return await mgr.act(lambda e, now: e.upsert_task(now, data["task"], who))
    if name == "task_delete":
        return await mgr.act(lambda e, now: e.delete_task(now, data["id"], who))
    raise EngineError("ukjent_handling", "Ukjent handling.")


def _ws_guard(admin_only: bool = False):
    def deco(fn):
        async def wrapper(hass, connection, msg):
            mgr = get_manager(hass)
            if mgr is None:
                connection.send_error(msg["id"], "ikke_klar", "Systemet er ikke klart ennå.")
                return
            uid = connection.user.id
            if admin_only:
                ok = connection.user.is_admin
            else:
                ok = connection.user.is_admin or await mgr.is_parent(uid)
            if not ok:
                connection.send_error(msg["id"], "ingen_tilgang", "Bare foreldre kan gjøre dette.")
                return
            try:
                connection.send_result(msg["id"], await fn(hass, mgr, uid, msg))
            except EngineError as err:
                connection.send_error(msg["id"], err.code, err.message)
        return wrapper
    return deco


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/state"})
@websocket_api.async_response
@_ws_guard()
async def ws_state(hass, mgr, uid, msg):
    snap = mgr.snapshot()
    snap["history"] = mgr.history(80)
    snap["all_tasks"] = list(mgr.engine.tasks.values())
    snap["is_admin"] = (await hass.auth.async_get_user(uid)).is_admin
    snap["tokens"] = [{"id": t["id"], "name": t["name"], "created": t["created"], "revoked": t["revoked"]} for t in mgr.tokens]
    return snap


def _simple(name: str, schema: dict, action: str):
    @websocket_api.websocket_command({vol.Required("type"): f"familie_oppdrag/{name}", **schema})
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
    _simple("payout", {}, "payout"),
    _simple("reset", {}, "reset"),
    _simple("task_save", {vol.Required("task"): dict}, "task_save"),
    _simple("task_delete", {vol.Required("id"): str}, "task_delete"),
]


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/token_create", vol.Required("name"): str})
@websocket_api.async_response
@_ws_guard(admin_only=True)
async def ws_token_create(hass, mgr, uid, msg):
    token = mgr.create_token(msg["name"])
    await mgr.save_tokens()
    return {"token": token, "note": "Vises bare én gang. Legg den inn på barnets enhet."}


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/token_revoke", vol.Required("token_id"): str})
@websocket_api.async_response
@_ws_guard(admin_only=True)
async def ws_token_revoke(hass, mgr, uid, msg):
    for t in mgr.tokens:
        if t["id"] == msg["token_id"]:
            t["revoked"] = True
    await mgr.save_tokens()
    return {"ok": True}


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/token_rename", vol.Required("token_id"): str, vol.Required("name"): str})
@websocket_api.async_response
@_ws_guard(admin_only=True)
async def ws_token_rename(hass, mgr, uid, msg):
    name = msg["name"].strip()[:40]
    if not name:
        raise ValueError("Navnet kan ikke være tomt.")
    for t in mgr.tokens:
        if t["id"] == msg["token_id"]:
            t["name"] = name
    await mgr.save_tokens()
    return {"ok": True}


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/pairing_create", vol.Required("name"): str})
@websocket_api.async_response
@_ws_guard(admin_only=True)
async def ws_pairing_create(hass, mgr, uid, msg):
    return mgr.create_pairing(msg["name"])


def register_websocket(hass: HomeAssistant) -> None:
    for cmd in [ws_state, ws_pairing_create, ws_token_create, ws_token_revoke, ws_token_rename, *WS_SIMPLE]:
        websocket_api.async_register_command(hass, cmd)
