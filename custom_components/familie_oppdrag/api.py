"""Tavla, barnas API og foreldre-kommandoene.

Alt krever innlogging i Home Assistant. Skjermer som ikke kan logge inn, bruker egne adresser under /skjerm/. Der må hver forespørsel ha en nøkkel
en administrator har laget for den ene skjermen (se tablets.py). Foreldre-kommandoene krever PIN i tillegg.
"""
from __future__ import annotations

import logging
import secrets
from http import HTTPStatus
from ipaddress import ip_address
from pathlib import Path
from typing import Any

import voluptuous as vol
from aiohttp import web

from homeassistant.components import websocket_api
from homeassistant.components.http import KEY_AUTHENTICATED, KEY_HASS_USER, HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.network import is_cloud_connection
from homeassistant.util import dt as dt_util
from homeassistant.util.network import is_local

from . import groceries, tablets
from .const import DOMAIN, VERSION
from .engine import EngineError
from .pin import make_record, valid_format

_LOGGER = logging.getLogger(__name__)
BASE = "/api/familie_oppdrag/barn"
BOARD = "/api/familie_oppdrag/tavle"
TABLET = "/api/familie_oppdrag/skjerm"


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


def tablet_of(hass: HomeAssistant, request, scope: str) -> dict[str, Any] | None:
    """Skjermen som spør, når nøkkelen er gyldig akkurat nå og gjelder dette. Virker bare hjemme, i tillegg til at nøkkelen kreves.

    Hodet X-Skjerm kan ikke andre nettsider sende hit, så de kan ikke bruke nøkkelen gjennom nettleseren til noen hjemme.
    """
    hub = hass.data.get(DOMAIN, {}).get("hub")
    if hub is None or not from_home(hass, request) or (request.method != "GET" and request.headers.get("X-Skjerm") != "1"):
        return None
    tablet = tablets.find(hub.board.tablets, request.cookies.get(tablets.COOKIE))
    return tablet if tablet and tablets.allows(tablet, scope, request.query.get("barn")) else None


def refused(view, hass: HomeAssistant) -> web.Response:
    """Siden viser da koden for å koble til skjermen."""
    mgr = get_manager(hass)
    if mgr is None:
        return view.json({"code": "ikke_klar", "message": "Home Assistant starter. Prøver igjen straks."}, HTTPStatus.SERVICE_UNAVAILABLE)
    return view.json({**mgr.locale(), "code": "koble_til", "message": "Skjermen må kobles til på nytt."}, HTTPStatus.UNAUTHORIZED)


def give_key(request, response: web.StreamResponse, key: str) -> None:
    response.set_cookie(tablets.COOKIE, key, max_age=tablets.MAX_AGE, path="/api/familie_oppdrag/skjerm", httponly=True, samesite="Strict", secure=request.secure)


class BarnView(HomeAssistantView):
    """Krever innlogging. Barnesiden kan bare melde oppdrag, starte/stoppe økter, be om sparing og melde bøker. Den kan aldri godkjenne noe eller endre saldo."""

    base = BASE

    def __init__(self, hass: HomeAssistant, path: str, method: str, fn):
        self.hass = hass
        self.url = f"{self.base}/{path}"
        self.name = f"{self.base.strip('/').replace('/', ':')}:{path.replace('/', ':')}"
        self._fn = fn
        setattr(self, method, self._handle)

    async def _handle(self, request):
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
            return self.json({**mgr.locale(), "code": err.code, "message": err.message}, HTTPStatus.BAD_REQUEST)
        except (KeyError, TypeError, ValueError):
            return self.json({"code": "ugyldig", "message": "Ugyldig forespørsel."}, HTTPStatus.BAD_REQUEST)


class TabletBarnView(BarnView):
    """Det samme for en skjerm uten innlogging. Nøkkelen til skjermen kontrolleres i hver forespørsel, før noe annet skjer."""

    requires_auth = False
    cors_allowed = False
    base = f"{TABLET}/barn"

    async def _handle(self, request):
        if tablet_of(self.hass, request, "barn") is None:
            return refused(self, self.hass)
        return await super()._handle(request)


async def _state(mgr, kid, body):
    snap = mgr.snapshot(kid)
    snap["history"] = kid.history(40)
    return mgr.hass.data[DOMAIN]["hub"].dress(snap, kid.key)


async def _look(mgr, kid, body):
    """Barnet velger utseende på sin egen side. Tomt er det samme som resten av familien."""
    hub = mgr.hass.data[DOMAIN]["hub"]
    hub.board.set_kid_look(kid.key, body.get("look"))
    await hub.save()
    return await _state(mgr, kid, {})


async def _submit(mgr, kid, body):
    sid = str(body["sid"])[:40]
    owner = mgr.owner("subs", sid)
    if owner is not kid and owner.owns(dt_util.utcnow(), "subs", sid):
        raise EngineError("ugyldig", "Prøv en gang til.")  # nummeret er brukt av et annet barn
    hub, task = mgr.hass.data[DOMAIN]["hub"], str(body["task_id"])
    photo = bool(body.get("photo") and (kid.engine.tasks.get(task) or {}).get("photo")) and not kid.owns(dt_util.utcnow(), "subs", sid)  # bare der en voksen har slått det på
    if photo:
        await hub.keep_proof(sid, body["photo"])
    try:
        await mgr.act(kid, lambda e, now: e.submit_task(now, sid, task, str(body.get("message", "")), photo))
    except EngineError:
        if photo:
            await hub.drop_proof(sid)
        raise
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
        ("carry", "post", _carry), ("book", "post", _book), ("look", "post", _look),
    ):
        hass.http.register_view(BarnView(hass, path, method, fn))
        hass.http.register_view(TabletBarnView(hass, path, method, fn))
    hass.http.register_view(BoardView(hass))
    hass.http.register_view(TabletBoardView(hass))
    hass.http.register_view(PairView(hass))
    hass.http.register_view(ShortView(hass))
    hass.http.register_view(FeedView(hass))
    hass.http.register_view(ProofView(hass))


# ---------------------------------------------------------------- den korte adressen
class ShortView(HomeAssistantView):
    """/tavla er lett å taste på et nettbrett. Adressen gir bare den tomme siden, uten noe om familien. Alt innhold hentes med nøkkelen til skjermen."""

    requires_auth = False
    cors_allowed = False
    url = "/tavla"
    extra_urls = ["/family"]
    name = "familie_oppdrag:tavla"

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request) -> web.StreamResponse:
        page = await self.hass.async_add_executor_job((Path(__file__).parent / "frontend/tavle.html").read_text, "utf-8")
        page = page.replace("<head>", f'<head>\n<base href="/familie_oppdrag_static/">\n<script>window.VERSJON = "{VERSION}";</script>', 1)
        return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-cache"})


class PairView(HomeAssistantView):
    """Koble til en skjerm. Gir bare en kode å vise fram, og nøkkelen først når en administrator har skrevet koden inn i Home Assistant.

    Ingenting om familien, og ingenting settes i gang, før det.
    """

    requires_auth = False
    cors_allowed = False
    url = f"{TABLET}/par"
    name = "api:familie_oppdrag:skjerm:par"

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def post(self, request) -> web.StreamResponse:
        hub, mgr = self.hass.data.get(DOMAIN, {}).get("hub"), get_manager(self.hass)
        if hub is None or mgr is None:
            return self.json({"code": "ikke_klar", "message": "Home Assistant starter. Prøver igjen straks."}, HTTPStatus.SERVICE_UNAVAILABLE)
        if request.headers.get("X-Skjerm") != "1" or not from_home(self.hass, request):
            return self.json({**mgr.locale(), "code": "ikke_hjemme", "message": "Skjermer kan bare kobles til på nettverket hjemme. Logg inn i Home Assistant i stedet."}, HTTPStatus.FORBIDDEN)
        try:
            body = await request.json()
            if not isinstance(body, dict):
                raise ValueError
            if body.get("hemmelig"):
                key = await hub.tablet_collect(body["hemmelig"])
                response = self.json({**mgr.locale(), "klar": key is not None})
                if key:
                    give_key(request, response, key)
                return response
            kid = body.get("barn") if body.get("barn") in mgr.kids else None
            return self.json({**mgr.locale(), **hub.pairing.begin(body.get("hva"), kid, request.remote or "")})
        except EngineError as err:
            return self.json({**mgr.locale(), "code": err.code, "message": err.message}, HTTPStatus.BAD_REQUEST)
        except ValueError:
            return self.json({"code": "ugyldig", "message": "Ugyldig forespørsel."}, HTTPStatus.BAD_REQUEST)


# ---------------------------------------------------------------- abonnement for kalenderen på telefonen
class FeedView(HomeAssistantView):
    """Google og Apple kan ikke logge inn i Home Assistant. Den lange, hemmelige lenken er derfor nøkkelen, og finnes bare når familien har slått den på."""

    requires_auth = False
    cors_allowed = False
    url = "/api/familie_oppdrag/kalender/{token}.ics"
    name = "api:familie_oppdrag:kalender"

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request, token: str) -> web.StreamResponse:
        hub = self.hass.data.get(DOMAIN, {}).get("hub")
        text = await hub.feed_text(token[:100]) if hub else None
        if text is None:
            return web.Response(status=HTTPStatus.NOT_FOUND)
        return web.Response(text=text, content_type="text/calendar", headers={"Cache-Control": "private, max-age=600", "X-Robots-Tag": "noindex", "X-Content-Type-Options": "nosniff"})


# ---------------------------------------------------------------- bilde av et oppdrag
class ProofView(HomeAssistantView):
    """Krever innlogging, eller den signerte adressen foreldrene får i varselet."""

    url = "/api/familie_oppdrag/bevis/{name}.jpg"
    name = "api:familie_oppdrag:bevis"

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request, name: str) -> web.StreamResponse:
        hub = self.hass.data.get(DOMAIN, {}).get("hub")
        raw = await hub.proof(name) if hub else None
        if raw is None:
            return web.Response(status=HTTPStatus.NOT_FOUND)
        return web.Response(body=raw, content_type="image/jpeg", headers={"Cache-Control": "private, max-age=3600", "X-Content-Type-Options": "nosniff"})


# ---------------------------------------------------------------- familietavla
class BoardView(HomeAssistantView):
    """Krever innlogging. Alt under voksen/ krever i tillegg en nøkkel, som bare gis ut når PIN-en er riktig."""

    url = BOARD + "/{path:.+}"
    name = "api:familie_oppdrag:tavle"

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    def _no(self, code: str, message: str, status: HTTPStatus) -> web.Response:
        mgr = get_manager(self.hass)
        return self.json({**(mgr.locale() if mgr else {}), "code": code, "message": message}, status)

    async def _run(self, request, fn) -> web.StreamResponse:
        hub, mgr = self.hass.data.get(DOMAIN, {}).get("hub"), get_manager(self.hass)
        if hub is None or mgr is None:
            return self._no("ikke_klar", "Home Assistant starter. Prøver igjen straks.", HTTPStatus.SERVICE_UNAVAILABLE)
        try:
            return await fn(hub, mgr)
        except EngineError as err:
            return self._no(err.code, err.message, HTTPStatus.BAD_REQUEST)
        except (AttributeError, KeyError, TypeError, ValueError):
            _LOGGER.debug("Ugyldig forespørsel til tavla", exc_info=True)
            return self._no("ugyldig", "Ugyldig forespørsel.", HTTPStatus.BAD_REQUEST)

    async def get(self, request, path: str) -> web.StreamResponse:
        async def fn(hub, mgr):
            if path == "state":
                return self.json(await hub.state(request.query.get("uke")))
            if path == "styring":
                return self.json(hub.control_view())
            if path == "sentral":
                self._central_open(hub, mgr, request)
                return self.json(await hub.central_view(bool(request.get(KEY_AUTHENTICATED))))
            if path.startswith("kamera/"):
                # Kameraene vises aldri uten innlogging, heller ikke når tavla er åpen for nettverket hjemme
                if not request.get(KEY_AUTHENTICATED):  # en skjerm med nøkkel får dem ikke
                    return self._no("logg_inn", "Logg inn i Home Assistant for å se kameraene.", HTTPStatus.FORBIDDEN)
                self._central_open(hub, mgr, request)
                raw = await hub.camera(path[7:])
                return web.Response(body=raw, content_type="image/jpeg", headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}) if raw else self._no("ikke_kontakt", "Får ikke bilde fra kameraet.", HTTPStatus.NOT_FOUND)
            if path == "maaned":
                return self.json(await hub.month(request.query.get("fra")))
            if path == "historikk":
                return self.json(await hub.adult_history(int(request.query.get("antall") or 100)))
            if path == "varer":
                return self.json([{"name": n[:1].upper() + n[1:], "icon": i, "section": s} for n, (s, i) in groceries.LISTS.get(mgr.tr.lang, groceries.ENGLISH).items()])
            if path == "vis":
                return self.json(await hub.picture_list())
            size, _, ident = path.partition("/")
            if size in ("vis", "liten") and (raw := await hub.picture(ident, size)):
                return web.Response(body=raw, content_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400", "X-Content-Type-Options": "nosniff"})
            if path.startswith("bilde/") and (raw := await hub.photo(path[6:])):
                return web.Response(body=raw, content_type="image/png", headers={"Cache-Control": "private, max-age=31536000", "X-Content-Type-Options": "nosniff"})
            if path.startswith("rettbilde/") and (raw := await hub.recipe_photo(path[10:])):
                return web.Response(body=raw, content_type="image/jpeg", headers={"Cache-Control": "private, max-age=31536000", "X-Content-Type-Options": "nosniff"})
            if path.startswith("plan/") and (raw := await hub.plan_page(path[5:])):
                return web.Response(body=raw, content_type="image/jpeg", headers={"Cache-Control": "private, max-age=31536000", "X-Content-Type-Options": "nosniff"})
            if path.startswith("oppskrift/") and (recipe := hub.board.recipe_view(path[10:])):
                return self.json(recipe)
            return self._no("ukjent", "Finnes ikke.", HTTPStatus.NOT_FOUND)
        return await self._run(request, fn)

    async def post(self, request, path: str) -> web.StreamResponse:
        async def fn(hub, mgr):
            body = await request.json()
            if not isinstance(body, dict):
                raise ValueError
            user = request.get(KEY_HASS_USER)
            uid = user.id if user else None
            week = request.query.get("uke")
            if path in ("styring", "sentral"):
                # Eget hode i forespørselen: andre nettsider får ikke sende det hit, så de kan ikke styre huset fra nettleseren til noen hjemme
                if request.headers.get("X-Styring") != "1":
                    return self._no("ugyldig", "Ugyldig forespørsel.", HTTPStatus.BAD_REQUEST)
                if path == "sentral":
                    key = self._central_open(hub, mgr, request)
                    await hub.central_act(body)
                    mgr.pin.touch(key)
                    return self.json(await hub.central_view(bool(request.get(KEY_AUTHENTICATED))))
                await hub.control_act(body)
                return self.json(hub.control_view())
            if path == "pin":
                return self.json({"token": await self._unlock(mgr, uid, str(body.get("pin") or ""))})
            if path.startswith("voksen/"):
                key = f"tavle-{request.headers.get('X-Tavle', '')}"
                if not mgr.pin.is_unlocked(key):
                    return self._no("pin_kreves", "Tast PIN-koden på nytt.", HTTPStatus.FORBIDDEN)
                if path == "voksen/skjerm/ny" and not (user and user.is_admin):
                    return self._no("bare_admin", "Bare en administrator kan koble til skjermer. Åpne Familien i Home Assistant på telefonen eller PC-en din, og logg inn som administrator.", HTTPStatus.FORBIDDEN)
                result = await hub.parent_act(path[7:], body, uid)
                mgr.pin.touch(key)
                return self.json({**await hub.state(week, parent=True), "result": result})
            added = await hub.act(path, body)
            return self.json({**await hub.state(week), "added": added or 0})
        return await self._run(request, fn)

    @staticmethod
    def _central_open(hub, mgr, request) -> str:
        """Familien kan velge at Hjemmesentral krever PIN. Da må skjermen ha en nøkkel som gjelder."""
        key = f"tavle-{request.headers.get('X-Tavle', '')}"
        if hub.board.central["pin"] and not mgr.pin.is_unlocked(key):
            raise EngineError("sentral_pin", "Tast PIN-koden for å åpne Hjemmesentral.")
        return key

    async def _unlock(self, mgr, uid: str | None, pin: str) -> str:
        if not mgr.pin.has_pin:
            if not await mgr.is_parent(uid):
                raise EngineError("ingen_pin", "En forelder må lage en PIN først, på siden Foreldre i Home Assistant.")
            if not valid_format(pin):
                raise EngineError("ugyldig_pin", "PIN må være 4 til 8 siffer.")
            mgr.pin.set_record(await self.hass.async_add_executor_job(make_record, pin))
            await mgr.save_pin()
        token = secrets.token_urlsafe(24)
        res = await self.hass.async_add_executor_job(mgr.pin.attempt, f"tavle-{token}", pin)
        if res == "last":
            raise EngineError("last", "For mange forsøk. Vent ti minutter og prøv igjen.")
        if res != "ok":
            raise EngineError("feil_pin", "Feil PIN.")
        return token


class TabletBoardView(BoardView):
    """Tavla på en skjerm uten innlogging. Nøkkelen til skjermen kontrolleres i hver forespørsel, før noe annet skjer."""

    requires_auth = False
    cors_allowed = False
    url = TABLET + "/tavle/{path:.+}"
    name = "api:familie_oppdrag:skjerm:tavle"

    async def get(self, request, path: str) -> web.StreamResponse:
        if (tablet := tablet_of(self.hass, request, "tavle")) is None:
            return refused(self, self.hass)
        response = await super().get(request, path)
        if path == "state" and await self.hass.data[DOMAIN]["hub"].tablet_seen(tablet):
            give_key(request, response, request.cookies[tablets.COOKIE])  # fornyes én gang i døgnet
        return response

    async def post(self, request, path: str) -> web.StreamResponse:
        return refused(self, self.hass) if tablet_of(self.hass, request, "tavle") is None else await super().post(request, path)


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
    for x in snap["submissions"]:
        if x.get("photo") and x["status"] == "venter":
            x["image"] = hass.data[DOMAIN]["hub"].proof_url(x["sid"])
    snap["is_admin"] = (await hass.auth.async_get_user(uid)).is_admin
    return hass.data[DOMAIN]["hub"].dress(snap)


@websocket_api.websocket_command({vol.Required("type"): "familie_oppdrag/look", vol.Required("look"): str, vol.Optional("barn"): str})
@websocket_api.async_response
@_ws_guard()
async def ws_look(hass, mgr, uid, msg):
    hub = hass.data[DOMAIN]["hub"]
    hub.board.set_look(msg["look"])
    await hub.save()
    return {"ok": True}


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
    return {**mgr.locale(), "look": hass.data[DOMAIN]["hub"].dress({"children": []})["look"], "dark": hass.states.is_state("sun.sun", "below_horizon"), "has_pin": mgr.pin.has_pin, "unlocked": mgr.pin.is_unlocked(uid)}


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
    for cmd in [ws_pin_status, ws_pin_setup, ws_pin_unlock, ws_pin_lock, ws_state, ws_look, *WS_SIMPLE]:
        websocket_api.async_register_command(hass, cmd)
