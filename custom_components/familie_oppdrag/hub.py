"""Familietavla i Home Assistant: samler kalendere, vær, handleliste og hvem som er hjemme, og lagrer det familien selv legger inn."""
from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import logging
import os
import re
import secrets
import time
from collections.abc import Awaitable, Callable
from datetime import date, datetime, timedelta
from datetime import time as clock
from typing import Any

import aiohttp

from homeassistant.components.calendar import CalendarEntityFeature
from homeassistant.components.calendar.const import DATA_COMPONENT as CALENDARS
from homeassistant.components.http.auth import async_sign_path
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er, floor_registry as fr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from . import adults, central, cook, doubles, feed, forecast, groceries, history, house, mail, mealie, pictures, places, recipes, rooms, school, stay, tablets, transport, trips, waste
from .board import MAX_PAGES, Board, clean, notes_of, read_event, who
from .const import (
    CONF_ADULTS, CONF_BOARD, CONF_CALENDARS, CONF_DINNER_TIME, CONF_MEALIE, CONF_PRIVATE, CONF_SHOPPING, CONF_WASTE, CONF_WASTE_SENSORS, CONF_WEATHER, DOMAIN, HISTORY_DIR, STORAGE_BOARD,
)
from .engine import EngineError
from .language import start_amounts
from .manager import Manager
from .web import fetch

_LOGGER = logging.getLogger(__name__)
EVENTS_SECONDS = 60
WEATHER_SECONDS = 600
MONTH_DAYS = 42  # seks uker, så hele måneden alltid er med
PNG = b"\x89PNG\r\n\x1a\n"
MAX_PHOTO = 500_000
WASTE_SECONDS = 43_200  # to ganger i døgnet
RETRY_SECONDS = 300
WASTE_PLATFORM = "waste_collection_schedule"  # integrasjonen i Marketplace, med renovasjonen i mange land
SEP = "\x1f"


class Hub:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, mgr: Manager) -> None:
        self.pairing = tablets.Pairing()
        self.hass = hass
        self.mgr = mgr
        self.options = dict(entry.options)
        self.board = Board()
        self.photos = hass.config.path(HISTORY_DIR, "bilder")
        self._school_next = 0.0
        self.quiet = False  # sant når tavla selv endrer valgene, og alt er tatt i bruk fra før
        self._store: Store = Store(hass, 1, STORAGE_BOARD)
        self._cache: dict[str, tuple[float, Any]] = {}
        self._lock = asyncio.Lock()
        self.problems: dict[str, str] = {}
        self._trips: dict[str, tuple[float, list[dict[str, Any]]]] = {}  # holdeplass: når den skal hentes igjen, og avgangene
        self._running: dict[str, asyncio.Task] = {}
        self._waste_next = 0.0
        self._mail_next = 0.0
        self._mealie_next = 0.0
        self._mealie_read: dict[str, tuple[float, str]] = {}  # oppskrift: når den skal leses igjen, og hvordan den så ut i planen
        self._mealie_saved = 0.0
        self._found: dict[str, dict[str, Any]] = {}  # adresser fra søket, med hvor de er
        self._routing, self._routed = asyncio.Lock(), 0.0
        self._located: dict[tuple[str, str], dict[str, Any]] = {}  # hvem som har fått en egen avreisetid, fra der telefonen er
        self._told_leaving: dict[str, tuple[dict[str, Any], list[str]]] = {}
        media = dict(hass.config.media_dirs)
        self.album = os.path.join(media.get("local") or next(iter(media.values()), None) or hass.config.path(HISTORY_DIR), pictures.FOLDER)
        self.thumbs = hass.config.path(HISTORY_DIR, "smabilder")  # ferdig krympede familiebilder
        self._tidy_next = 0.0
        self._sent = 0.0
        self._started = dt_util.now()
        self._left = dt_util.now()  # sist det ble sett etter hvem som må gå
        self._watching: Callable[[], None] | None = None  # det i huset det følges med på
        self._signed: dict[str, tuple[float, str]] = {}  # adressene til bildene av oppdrag
        self.proofs = hass.config.path(HISTORY_DIR, "bevis")
        self.adult_log = hass.config.path(HISTORY_DIR, "historikk-voksne.jsonl")  # bare det nyeste trykket skrives, og filen leses først når noen åpner historikken
        self._swept: date | None = None  # dagen utgåtte ukeplaner sist ble ryddet
        self._asked: dict[str, dict[str, Any]] = {}  # turene det er spurt om på telefonen

    # ---------- lagring ----------
    async def async_load(self) -> None:
        data = await self._store.async_load()
        self.board = Board(data)
        self.board.country = self.hass.config.country or "NO"
        self._mealie_entry()
        self._sync_people(first=data is None)
        self._share_phones()
        if data is None:
            self.board.pages = True if self.mgr.fresh else None  # nye familier får det fine utseendet med en gang
            await self.save()
        self.mgr.hooks.append(self._on_task)
        self.mgr.proof = self.proof_url
        self._watch()
        if self.hass.is_running:
            self._tick_mealie()

    def close(self) -> None:
        if task := self._running.get("mealie"):  # ellers kunne den lagret over det som gjelder etter en ny start
            task.cancel()
        if self._watching:
            self._watching()
            self._watching = None

    async def save(self) -> None:
        await self._store.async_save(self.board.dump())

    def _sync_people(self, first: bool) -> None:
        """Barna fra integrasjonen står alltid i familien. Første gang tas også de voksne med."""
        keys = set(self.mgr.kids)
        for p in [p for p in self.board.people if p.get("kid") and p["kid"] not in keys]:
            self.board.delete_person(p["id"])
        if first:
            for name in (n.strip() for n in (self.options.get(CONF_ADULTS) or "").split(",")):
                if name:
                    try:
                        self.board.save_person({"name": name})
                    except EngineError:
                        pass
        for kid in self.mgr.kids.values():
            person = next((p for p in self.board.people if p.get("kid") == kid.key), None) or next(
                (p for p in self.board.people if not p.get("kid") and p["name"].casefold() == kid.name.casefold()), None)
            if person is None:
                try:
                    person = self.board.save_person({"name": kid.name})
                except EngineError:
                    _LOGGER.warning("Fikk ikke plass til %s på familietavla", kid.name)
                    continue
            person.update(kid=kid.key, name=kid.name)

    # ---------- hjelpere ----------
    async def _cached(self, key: str, seconds: float, get: Callable[[], Awaitable[Any]]) -> Any:
        hit = self._cache.get(key)
        if hit and hit[0] > time.monotonic():
            return hit[1]
        value = await get()
        self._cache[key] = (time.monotonic() + seconds, value)
        for old in [k for k, v in self._cache.items() if v[0] <= time.monotonic()]:
            del self._cache[old]
        return value

    def _forget_events(self) -> None:
        for key in [k for k in self._cache if k.startswith("events")]:
            del self._cache[key]

    async def _ask(self, domain: str, service: str, data: dict[str, Any], entity: str, answer: bool = False) -> dict[str, Any]:
        """Kall en handling i Home Assistant, og gjør feil om til noe familien kan forstå."""
        try:
            res = await self.hass.services.async_call(domain, service, {**data, "entity_id": entity}, blocking=True, return_response=answer)
        except Exception as err:  # noqa: BLE001 - integrasjonene bak kan svikte på alle måter
            _LOGGER.warning("%s.%s svarte ikke for %s: %s", domain, service, entity, err)
            raise EngineError("ikke_kontakt", f"Får ikke kontakt med {self.name(entity)} nå.") from err
        return (res or {}).get(entity) or {}

    def name(self, entity: str) -> str:
        state = self.hass.states.get(entity)
        return state.name if state else entity

    def _entities(self, key: str) -> list[str]:
        value = self.options.get(key) or []
        return [value] if isinstance(value, str) else list(value)

    # ---------- kalender ----------
    def _calendar(self, entity: str) -> Any:
        component = self.hass.data.get(CALENDARS)
        return component.get_entity(entity) if component else None

    async def _read_calendar(self, entity: str, first: date, days: int) -> list[Any]:
        cal = self._calendar(entity)
        if cal is None:
            self.problems[entity] = f"Finner ikke {self.name(entity)}."
            return []
        try:
            async with asyncio.timeout(15):
                events = await cal.async_get_events(self.hass, dt_util.start_of_local_day(first), dt_util.start_of_local_day(first + timedelta(days=days)))
        except Exception as err:  # noqa: BLE001 - én kalender som svikter, skal ikke ta med seg tavla
            if entity not in self.problems:
                _LOGGER.warning("Fikk ikke hentet %s: %s", entity, err)
            self.problems[entity] = f"Får ikke hentet {self.name(entity)}."
            return []
        self.problems.pop(entity, None)
        return events

    @staticmethod
    def _iso(value: date | datetime) -> str:
        return dt_util.as_local(value).isoformat() if isinstance(value, datetime) else value.isoformat()

    async def _events(self, first: date, days: int) -> list[dict[str, Any]]:
        async def get() -> list[dict[str, Any]]:
            entities, private = self._entities(CONF_CALENDARS), set(self._entities(CONF_PRIVATE))
            lists = await asyncio.gather(*(self._read_calendar(e, first, days) for e in entities))
            out: dict[tuple, dict[str, Any]] = {}
            for entity, events in zip(entities, lists, strict=True):
                owners = [p["id"] for p in self.board.people if entity in p.get("calendars", [])]
                cal = self._calendar(entity)
                can = bool(cal and (cal.supported_features or 0) & CalendarEntityFeature.DELETE_EVENT)
                for e in events:
                    hidden = entity in private
                    title = "Opptatt" if hidden else (e.summary or "Uten navn").strip()
                    people = who(e.summary or "", e.description, owners, self.board.people)  # hvem som er opptatt, vises. Hva det er, gjør det ikke
                    start, end = self._iso(e.start), self._iso(e.end)
                    same = out.get((title, start, end))
                    if same:  # samme avtale i flere kalendere vises én gang
                        same["people"] += [p for p in people if p not in same["people"]]
                        continue
                    out[(title, start, end)] = {
                        "id": SEP.join((entity, e.uid or "", e.recurrence_id or "")), "title": title, "start": start, "end": end, "all_day": e.all_day,
                        "people": list(people), "place": None if hidden else clean(e.location, 250) or None, "notes": None if hidden else notes_of(e.description) or None,
                        "editable": bool(can and e.uid and not hidden), **({"private": True} if hidden else {}), "repeats": bool(e.recurrence_id)}
            return list(out.values())
        return await self._cached(f"events-{first}-{days}", EVENTS_SECONDS, get)

    # ---------- ut på nettet ----------
    async def _get(self, request: tuple[str, str, dict[str, Any]], headers: dict[str, str], who: str, plain: bool = False) -> Any:
        method, url, extra = request
        try:
            async with async_get_clientsession(self.hass).request(method, url, headers=headers, timeout=aiohttp.ClientTimeout(total=12), **extra) as r:
                r.raise_for_status()
                return await r.text() if plain else await r.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            _LOGGER.debug("%s svarte ikke: %s", who, err)
            raise EngineError("ikke_kontakt", f"Får ikke kontakt med {who} nå. Prøv igjen om litt.") from err

    def _background(self, key: str, work: Awaitable[None]) -> asyncio.Task:
        """Hent i bakgrunnen, så tavla aldri venter på et tregt nett. Én henting om gangen for hver ting."""
        task = self.hass.async_create_background_task(work, f"familie_oppdrag {key}")
        self._running[key] = task
        task.add_done_callback(lambda _: self._running.pop(key, None))
        return task

    # ---------- buss, bane og tog ----------
    async def _trip(self, stop: dict[str, Any]) -> None:
        source, key = stop["source"], f"{stop['source']} {stop['stop']}"
        old = self._trips.get(key, (0, []))[1]
        try:
            data = await self._get(transport.departures(source, stop["stop"]), transport.HEADERS[source], {"entur": "Entur"}.get(source, "Transitous"))
            self._trips[key] = (time.monotonic() + transport.SECONDS[source], transport.read_departures(source, data))
            self.problems.pop(key, None)
        except EngineError as err:
            self._trips[key] = (time.monotonic() + transport.SECONDS[source], old)  # de gamle avgangene gjelder til de har gått
            self.problems[key] = f"{stop['name']}: {err.message}"
        except (KeyError, TypeError, ValueError):
            _LOGGER.debug("Uventet svar om %s", stop["name"], exc_info=True)
            self._trips[key] = (time.monotonic() + RETRY_SECONDS, old)
            self.problems[key] = f"{stop['name']}: Forstår ikke svaret om avganger."

    async def _stops(self, now: datetime) -> list[dict[str, Any]]:
        first = []
        for stop in self.board.stops:
            key = f"{stop['source']} {stop['stop']}"
            if key not in self._running and self._trips.get(key, (0, []))[0] <= time.monotonic():
                task = self._background(key, self._trip(stop))
                if key not in self._trips:
                    first.append(task)
        if first:
            await asyncio.wait(first, timeout=2)
        return [{"id": s["id"], "name": s["name"], "walk": s["walk"], "credit": transport.CREDIT[s["source"]], "ready": (key := f"{s['source']} {s['stop']}") in self._trips,
                 "departures": transport.upcoming(s, self._trips.get(key, (0, []))[1], now)} for s in self.board.stops]

    async def _stop_search(self, text: Any) -> list[dict[str, Any]]:
        source = transport.source_for(self.hass.config.country)
        data = await self._get(transport.search(source, text, self.hass.config.latitude, self.hass.config.longitude), transport.HEADERS[source], "søket etter holdeplasser")
        return transport.read_search(source, data)

    async def _stop_routes(self, stop: Any) -> list[dict[str, Any]]:
        """Linjene fra holdeplassen. Mange avganger, så også de som går sjelden kommer med."""
        old = next((s for s in self.board.stops if s["stop"] == stop), None)
        source = old["source"] if old else transport.source_for(self.hass.config.country)
        return transport.routes(transport.read_departures(source, await self._get(transport.departures(source, str(stop)[:200], 150), transport.HEADERS[source], "rutetabellen")))

    # ---------- adresser og reisetid ----------
    async def _place_search(self, text: Any) -> list[dict[str, Any]]:
        if not self.board.drive["places"]:
            return []
        source, c = transport.source_for(self.hass.config.country), self.hass.config
        request = places.search(source, text, c.latitude, c.longitude)

        async def get() -> list[dict[str, Any]]:
            return places.read_search(source, await self._get(request, transport.HEADERS[source], "adressesøket"))
        found = await self._cached(f"sted-{str(request[2]).casefold()}", 3600, get)
        for x in found:
            self._found[places.key(x["text"])] = x
        while len(self._found) > 300:
            del self._found[next(iter(self._found))]
        return [{k: x[k] for k in ("text", "name", "where", "street")} for x in found]

    async def _spot(self, place: Any) -> tuple[str, dict[str, Any]]:
        """Hvor stedet er. Har familien brukt det før, spørres det ikke igjen."""
        key, c = places.key(place), self.hass.config
        if not self.board.drive["places"] or not key:
            raise EngineError("ugyldig", "Adresseforslag og reisetid er slått av.")
        if not (c.latitude or c.longitude):
            raise EngineError("ukjent_hjem", "Home Assistant vet ikke hvor dere bor. Sett posisjonen under Innstillinger, System, Generelt.")
        known, home = self.board.places.get(key), [round(c.latitude, 3), round(c.longitude, 3)]
        if known is None or known.get("home") != home:
            hit = self._found.get(key)
            for text in dict.fromkeys((str(place), str(place).split(",")[0])):  # «Idrettsparken, bane 2» finnes som «Idrettsparken»
                if hit is None:
                    hit = next((x for f in await self._place_search(text) if places.fits(text, x := self._found[places.key(f["text"])])), None)
            if hit is None:
                raise EngineError("ukjent_sted", "Fant ikke stedet. Skriv adressen, og velg et av forslagene.")
            known = {"name": hit["text"], "lat": hit["lat"], "lon": hit["lon"], "home": home}
            await self._know(key, known)
        return key, known

    async def _know(self, key: str, known: dict[str, Any]) -> None:
        async with self._lock:
            self.board.places.pop(key, None)
            self.board.places[key] = known
            while len(self.board.places) > places.MAX_PLACES:
                del self.board.places[next(iter(self.board.places))]
            await self.save()

    async def _drive_time(self, mode: str, start: tuple[float, float], to: dict[str, Any], via: tuple[float, float] | None = None) -> dict[str, float]:
        async with self._routing:  # rutetjenesten vil ha høyst én spørring i sekundet
            await asyncio.sleep(max(0.0, 1.1 - (time.monotonic() - self._routed)))
            self._routed = time.monotonic()
            return places.read_route(await self._get(places.route(mode, start, to, via), transport.HEADERS[transport.TRANSITOUS], "rutetjenesten"))

    async def _ride(self, start: tuple[float, float], to: dict[str, Any], at: datetime, arrive: bool = True) -> dict[str, Any]:
        """Med buss, bane, tog eller båt."""
        source = transport.source_for(self.hass.config.country)
        return places.read_transit(source, await self._get(places.transit(source, start, to, at, arrive), transport.HEADERS[source], "reiseplanleggeren"), at, arrive)

    async def _travel(self, place: Any, mode: str, start: Any = None) -> dict[str, Any]:
        """Hvor lang tid turen tar hjemmefra. Spørres det om det samme igjen, brukes svaret fra sist."""
        if mode != "buss" and mode not in places.MODES:
            raise EngineError("ugyldig", "Adresseforslag og reisetid er slått av.")
        key, known = await self._spot(place)
        home = (self.hass.config.latitude, self.hass.config.longitude)
        if mode == "buss":
            try:
                at = datetime.fromisoformat(str(start))
                at = at.astimezone(dt_util.now().tzinfo) if at.tzinfo else at.replace(tzinfo=dt_util.now().tzinfo)
            except ValueError as err:
                raise EngineError("ugyldig_tid", "Sjekk tiden.") from err
            while at < dt_util.now():  # turen gjelder hver uke, så den neste er like god
                at += timedelta(days=7)
            try:
                ride = await self._cached(f"reise-{key}-{at.isoformat()}", 1800, lambda: self._ride(home, known, at - timedelta(minutes=places.MARGIN)))
            except EngineError as err:
                if err.code != "ingen_reise":
                    raise
                raise EngineError("ingen_reise", f"Ingen buss eller bane er framme til kl. {at.strftime('%H:%M')}.") from err
            return {"mode": mode, "name": known["name"], **ride, "walk": places.before_start(ride["leave"], at)}
        if mode not in known:
            known = {**known, mode: await self._drive_time(mode, home, known)}
            await self._know(key, known)
        return {"mode": mode, "name": known["name"], **known[mode], "walk": places.leave_before(known[mode]["min"])}

    # ---------- der telefonen er ----------
    def _app(self, phone: str) -> ConfigEntry | None:
        """Telefonen bak et varsel."""
        return next((e for e in self.hass.config_entries.async_entries("mobile_app") if f"mobile_app_{slugify(e.data.get('device_name') or e.title)}" == phone), None)

    def _position(self, person: dict[str, Any]) -> tuple[float, float] | None:
        """Helst fra telefonen som er valgt, ellers fra personen i Home Assistant."""
        states = []
        for phone in self._phones_of(person)[:1]:
            if app := self._app(phone):
                states += [self.hass.states.get(e.entity_id) for e in er.async_entries_for_config_entry(er.async_get(self.hass), app.entry_id) if e.domain == "device_tracker"]
        states.append(self.hass.states.get(person["tracker"]) if person.get("tracker") else next((s for s in self.hass.states.async_all("person") if s.name.casefold() == person["name"].casefold()), None))
        for s in states:
            if s is None or s.state in ("unknown", "unavailable"):
                continue
            if isinstance(s.attributes.get("latitude"), (int, float)) and isinstance(s.attributes.get("longitude"), (int, float)):
                return s.attributes["latitude"], s.attributes["longitude"]
            if s.state == "home":
                return self.hass.config.latitude, self.hass.config.longitude
        return None

    def _way(self, phone: str, e: dict[str, Any], mode: str) -> list[dict[str, str]]:
        """Knappen «Veibeskrivelse», slik telefonen forstår den."""
        if not e.get("place"):
            return []
        app = self._app(phone)
        data = app.data if app else {}
        return [places.directions(self.board.drive["maps"], str(data.get("os_name") or "").casefold(), data.get("os_version"), str(e["place"]), self.board.places.get(places.key(e["place"])), mode)]

    async def _locate(self, e: dict[str, Any], person: dict[str, Any], test: bool = False) -> None:
        """Spør telefonen hvor den er, regn ut turen derfra, og si når det er på tide å dra."""
        phones, key = self._phones_of(person), (trips.token(trips.occasion(e)), person["id"])
        if not phones:
            raise EngineError("ingen_telefon", f"{person['name']} har ingen telefon. Velg den under Familien.")
        await self._quietly("notify", phones[0], {"message": "request_location_update"})
        await asyncio.sleep(12)  # telefonen får litt tid. Svarer den ikke, brukes det siste stedet
        here = self._position(person)
        if here is None:
            raise EngineError("ukjent_posisjon", f"Home Assistant vet ikke hvor telefonen til {person['name']} er.")
        _, to = await self._spot(e["place"])
        start, now, mode = datetime.fromisoformat(e["start"]), dt_util.now(), (e.get("trip") or {}).get("mode") or self.board.drive["mode"]
        home = (self.hass.config.latitude, self.hass.config.longitude)
        fetch = person["id"] not in e["people"] and places.meters(here, home) > places.THERE  # sjåføren henter barna hjemme først
        if places.meters(here, (to["lat"], to["lon"])) < places.THERE:
            self._located[key] = {"e": e, "phones": phones, "done": True}
            if test:
                await self._tell_go(key, e, phones, now, ["Du er der alt."], mode)
            return
        if fetch and mode == "buss":
            mode = "bil"
        if mode == "buss":
            try:
                ride = await self._ride(here, to, start - timedelta(minutes=places.MARGIN))
                if datetime.fromisoformat(ride["leave"]) < now:
                    raise EngineError("for_sent", "")
            except EngineError:
                ride = await self._ride(here, to, now, arrive=False)
            leave, there, text = datetime.fromisoformat(ride["leave"]), datetime.fromisoformat(ride["arrive"]), places.words(ride["legs"])
        else:
            way = await self._drive_time(mode, here, to, home if fetch else None)
            leave = start - timedelta(minutes=places.leave_before(way["min"]))
            there = max(leave, now) + timedelta(minutes=way["min"])
            text = [f"Ca. {way['min']} min {places.HOW[mode]} fra der du er nå."] + (["Da er turen innom hjemme regnet med."] if fetch else [])
        if there > start:
            text.append(f"Du er framme ca. kl. {there.strftime('%H:%M')}.")
        self._located[key] = {"e": e, "phones": phones, "leave": leave, "text": text, "mode": mode, "done": leave <= now}
        await self._tell_go(key, e, phones, leave, text, mode)

    async def _tell_go(self, key: tuple[str, str], e: dict[str, Any], phones: list[str], leave: datetime, text: list[str], mode: str) -> None:
        title = "Nå bør du dra" if leave <= dt_util.now() else f"Dra kl. {leave.strftime('%H:%M')}"
        lines = [f"{trips.headline(e['title'], '')} kl. {e['start'][11:16]}.", *text]
        for phone in phones:
            await self.mgr.tell_phones([phone], {"title": title, "message": " ".join(self.mgr.tr(x) for x in lines), "data": {
                "tag": f"fo_dra_{key[0]}", "group": "familie_oppdrag", "url": "/familietavla", "clickAction": "/familietavla", "push": {"interruption-level": "time-sensitive"},
                "actions": [*self._way(phone, e, mode), {"action": f"FO_DRAR_{key[0]}_{key[1]}", "title": "Jeg drar nå"}]}})

    async def _try_locate(self, e: dict[str, Any], person: dict[str, Any]) -> None:
        try:
            await self._locate(e, person)
        except EngineError as err:  # da kommer det vanlige varselet om når dere må gå
            _LOGGER.info("Fikk ikke regnet ut turen for %s: %s", person["name"], err.message)

    async def _tick_located(self, before: datetime, now: datetime) -> None:
        if not self.board.drive["locate"]:
            self._located.clear()
            return
        events = await self._agenda(now.date())
        for e, ident in trips.to_locate(self.board, events, before, now):
            person = next(p for p in self.board.people if p["id"] == ident)
            self._background(f"sted {trips.token(trips.occasion(e))} {ident}", self._try_locate(e, person))
        still = {trips.token(trips.occasion(e)): e for e in events}
        for key, x in list(self._located.items()):
            e = still.get(key[0])
            if e is None or datetime.fromisoformat(e["start"]) < now or (e.get("trip") or {}).get("gone"):  # avlyst, flyttet, begynt eller alt dratt
                del self._located[key]
            elif not x["done"] and x["leave"] <= now:
                x["done"] = True
                await self._tell_go(key, e, x["phones"], x["leave"], x["text"], x["mode"])

    async def drives(self, ident: str) -> None:
        """«Jeg drar nå», trykket i varselet. Er avtalen bare for én, er hele turen i gang."""
        key = tuple(ident.split("_", 1))
        x = self._located.get(key)
        if x is None:
            return
        x["done"] = True
        await self.mgr.tell_phones(x["phones"], {"message": "clear_notification", "data": {"tag": f"fo_dra_{key[0]}"}})
        if x["e"]["people"] == [key[1]]:
            await self.left(key[0])

    async def _locate_test(self) -> str:
        """Prøv med den neste avtalen som har en adresse."""
        now = dt_util.now()
        chosen = [p for p in self.board.people if p["id"] in self.board.drive["locate_who"]]
        if not chosen:
            raise EngineError("ingen_valgt", "Velg hvem det gjelder.")
        ahead = [e for e in sorted(await self._agenda(now.date()), key=lambda e: e["start"]) if e.get("place") and not (e.get("all_day") or e.get("free") or e.get("private") or e.get("school")) and datetime.fromisoformat(e["start"]) > now]
        e, problem = None, EngineError("ingen_avtale", "Legg inn en avtale med adresse først.")
        for x in ahead[:5]:  # «Hos Ella» finnes ikke på kartet. Da prøves den neste
            try:
                await self._spot(x["place"])
            except EngineError as err:
                problem = err
                continue
            e = x
            break
        if e is None:
            raise problem
        for p in chosen:
            key = (trips.token(trips.occasion(e)), p["id"])
            old = self._located.get(key)
            await self._locate({**e, "people": e["people"] if p["id"] in e["people"] else [p["id"]]}, p, test=True)
            self._located.pop(key, None)
            if old:
                self._located[key] = old
        return str(e["title"])

    # ---------- avfall ----------
    def _waste_calendars(self) -> list[str]:
        """De familien har valgt. Har de ikke valgt noen, brukes kalenderne til Waste Collection Schedule."""
        return self._entities(CONF_WASTE) or sorted(e.entity_id for e in er.async_get(self.hass).entities.values() if e.platform == WASTE_PLATFORM and e.domain == "calendar" and not e.disabled_by)

    async def _waste_search(self, text: Any) -> list[dict[str, str]]:
        """Alle som har oppslag, spørres samtidig. Svarer ikke én av dem, vises det de andre fant."""
        asks = {"trv": (waste.trv_search(text), waste.read_trv_search), "rir": (waste.rir_search(text), waste.read_rir_search)}
        got = await asyncio.gather(*(self._get(ask, transport.HEADERS[transport.TRANSITOUS], waste.WHO[k]) for k, (ask, _) in asks.items()), return_exceptions=True)
        if failed := [x for x in got if isinstance(x, BaseException)]:
            if len(failed) == len(got) or not isinstance(failed[0], EngineError):
                raise failed[0]
        return [{**x, "from": waste.WHO[k]} for (k, (_, read)), data in zip(asks.items(), got, strict=True) if not isinstance(data, BaseException) for x in read(data)]

    async def _waste_days(self, ident: str, today: date) -> list[dict[str, str]]:
        source, headers = waste.source_of(ident), transport.HEADERS[transport.TRANSITOUS]
        if source == "rir":
            days = await waste.rir_plan(ident, today, lambda ask: self._get(ask, headers, waste.WHO[source], plain=True))
            if not days:
                raise EngineError("ingen_dager", "Fant ingen tømmedager for adressen hos RIR.")
            return days
        return waste.read_trv_plan(await self._get(waste.trv_plan(ident, today), headers, waste.WHO[source]))

    async def _waste_fetch(self) -> None:
        address = self.board.waste["address"]
        if not address:
            return
        today = dt_util.now().date()
        try:
            data = await self._waste_days(address["id"], today)
        except EngineError as err:
            self._waste_next, self.problems["avfall"] = time.monotonic() + RETRY_SECONDS, err.message  # planen fra sist gjelder så lenge
            return
        if self.board.waste["address"] == address:
            self.board.waste["items"] = [x for x in self.board.waste["items"] if x["date"] < today.isoformat() and x["date"] > (today - timedelta(days=14)).isoformat()] + data
            self._waste_next = time.monotonic() + WASTE_SECONDS
            self.problems.pop("avfall", None)
            await self.save()

    async def _waste(self, first: date, days: int) -> list[dict[str, str]]:
        if self.board.waste["address"] and self._waste_next <= time.monotonic() and "avfall" not in self._running:
            self._background("avfall", self._waste_fetch())
        found = [*await self._waste_events(first, days), *self._waste_sensors(), *self.board.waste["items"], *waste.expand(self.board.waste["plans"], first, days)]
        return waste.merge(found, first, days, self.board.waste["colors"])

    def _waste_sensors(self) -> list[dict[str, str]]:
        """Neste tømming fra sensorer familien har valgt, én for hver type avfall. Leses direkte, så en endring vises med en gang."""
        out, today, tz = [], dt_util.now().date(), dt_util.get_default_time_zone()
        for entity in self._entities(CONF_WASTE_SENSORS):
            state = self.hass.states.get(entity)
            if state is None or state.state in ("unavailable", "unknown", "none", "None", ""):
                self.problems.pop(entity, None)  # ingen dato akkurat nå, for eksempel mens Home Assistant starter
                continue
            day = waste.read_state(state.state, today, tz, state.attributes.get("unit_of_measurement"), self.hass.config.country == "US")
            if day is None:
                self.problems[entity] = f"Forstår ikke datoen fra {self.name(entity)}."
                continue
            self.problems.pop(entity, None)
            out.append({"date": day, "name": state.name})
        return out

    async def _waste_events(self, first: date, days: int) -> list[dict[str, str]]:
        async def get() -> list[dict[str, str]]:
            out: dict[tuple[str, str], None] = {}
            for entity in self._waste_calendars():
                for e in await self._read_calendar(entity, first, days):
                    out[(self._iso(e.start)[:10], (e.summary or "Avfall").strip())] = None
            return [{"date": d, "name": n} for d, n in sorted(out)]
        return await self._cached(f"events-avfall-{first}-{days}", EVENTS_SECONDS * 30, get)

    # ---------- posten ----------
    async def _mail_fetch(self, country: str, code: str) -> list[str]:
        return mail.read(country, await self._get(mail.request(country, code), transport.HEADERS[transport.TRANSITOUS], mail.SERVICES[country]))

    async def _mail_refresh(self) -> None:
        have, today = dict(self.board.mail), dt_util.now().date()
        try:
            found = await self._mail_fetch(have["country"], have["code"])
        except EngineError:  # dagene fra sist gjelder så lenge
            self._mail_next = time.monotonic() + RETRY_SECONDS * 6
            return
        if (self.board.mail["country"], self.board.mail["code"]) == (have["country"], have["code"]):
            old = [d for d in self.board.mail["days"] if (today - timedelta(days=14)).isoformat() < d < found[0]]
            self._mail_next = time.monotonic() + WASTE_SECONDS
            if old + found != self.board.mail["days"]:
                self.board.mail["days"] = old + found
                await self.save()

    def _mail_days(self, first: date, count: int) -> list[str]:
        if self.board.mail["code"] and self._mail_next <= time.monotonic() and "post" not in self._running:
            self._background("post", self._mail_refresh())
        return mail.days(self.board.mail, first, count, self.board.public)

    def _mail_view(self, monday: date, now: datetime) -> dict[str, Any]:
        today = now.date().isoformat()
        return {"days": self._mail_days(monday, 14), "today": now.hour < mail.UNTIL and today in self._mail_days(now.date(), 1) and "post" not in self.board.done.get(today, [])}

    def _mail_settings(self, today: date) -> dict[str, Any]:
        have = self.board.mail
        return {"lookup": mail.SERVICES.get(self.hass.config.country or "NO"), "code": have["code"], "from": mail.SERVICES.get(have["country"]), "plan": mail.turned(have["plan"], today) if have["plan"] else None, "next": self._mail_days(today, 21)[:3]}

    async def _set_mail(self, name: str, b: dict[str, Any]) -> None:
        empty = {"country": None, "code": None, "days": [], "plan": None}
        if name == "mail/code":
            country = self.hass.config.country or "NO"
            if country not in mail.SERVICES:
                raise EngineError("ugyldig", "Velg dagene selv.")
            code = mail.read_code(country, b.get("code"))
            self.board.mail = {**empty, "country": country, "code": code, "days": await self._mail_fetch(country, code)}
            self._mail_next = time.monotonic() + WASTE_SECONDS
        elif name == "mail/plan":
            self.board.mail = {**empty, "plan": mail.read_plan(b.get("weeks"), dt_util.now().date())}
        else:
            self.board.mail = empty
        await self.save()

    def _target(self, people: list[str]) -> str:
        """Kalenderen en ny avtale havner i: personens egen når det bare gjelder én, ellers en felles.

        Aldri en som bare viser «Opptatt». Der ville avtalen blitt borte for den som skrev den.
        """
        usable = [e for e in self._entities(CONF_CALENDARS) if (c := self._calendar(e)) and (c.supported_features or 0) & CalendarEntityFeature.CREATE_EVENT]
        if not usable:
            raise EngineError("ingen_kalender", "Ingen av kalenderne kan ta imot nye avtaler. Velg en i innstillingene til Familie-oppdrag.")
        hidden = set(self._entities(CONF_PRIVATE))
        usable = [e for e in usable if e not in hidden]
        if not usable:
            raise EngineError("bare_opptatt", "Kalenderne viser bare «Opptatt». Velg «Alt om avtalene» på en av dem under Foreldre, Kalendere.")
        owners = {e: [p["id"] for p in self.board.people if e in p.get("calendars", [])] for e in usable}
        if len(people) == 1 and (own := next((e for e in usable if owners[e] == people), None)):
            return own
        return next((e for e in usable if not owners[e]), None) or next((e for e in usable if people and owners[e] and set(owners[e]) <= set(people)), usable[0])

    def _parse_id(self, ident: Any) -> tuple[Any, str, str]:
        entity, uid, recurrence = (str(ident).split(SEP) + ["", ""])[:3]
        cal = self._calendar(entity) if entity in self._entities(CONF_CALENDARS) and entity not in self._entities(CONF_PRIVATE) else None
        if cal is None or not uid:
            raise EngineError("ukjent_avtale", "Fant ikke avtalen.")
        return cal, uid, recurrence

    async def save_event(self, body: dict[str, Any]) -> None:
        ids = [p["id"] for p in self.board.people]
        event = read_event(body, ids, dt_util.get_default_time_zone())
        people = [] if len(event["people"]) == len(ids) else event["people"]
        read = date.fromisoformat if event["all_day"] else datetime.fromisoformat
        old = self._parse_id(body["id"]) if body.get("id") else None
        entity = self._target(people)
        # Velges det selv hvem det gjelder, og det ikke er deres egen kalender, står navnene i beskrivelsen
        owners = [p["id"] for p in self.board.people if entity in p.get("calendars", [])]
        names = [p["name"] for p in self.board.people if p["id"] in people]
        data = {"summary": event["title"], "dtstart": read(event["start"]), "dtend": read(event["end"])}
        text = [event["notes"]] if event["notes"] else []
        if sorted(owners) != sorted(people):
            text.append(("Hvem: " if self.mgr.tr.lang in ("nb", "da") else "Who: ") + (", ".join(names) if names else self.mgr.tr("Alle").lower()))
        if text:
            data["description"] = "\n\n".join(text)
        if event["place"]:
            data["location"] = event["place"]
        await self._change(self._calendar(entity).async_create_event(**data), "lagre avtalen")
        if old:
            await self._remove(*old)
        way = body.get("trip")
        if isinstance(way, dict) and event["place"] and not event["all_day"]:
            walk = way.get("walk")
            if walk is None and way.get("auto"):  # lagret før svaret var kommet
                try:
                    walk = (await self._travel(event["place"], str(way.get("mode")), event["start"]))["walk"]
                except EngineError:
                    walk = None
            async with self._lock:
                trips.set_way(self.board, event, walk, way.get("mode"), way.get("before"))
                await self.save()

    async def delete_event(self, ident: Any) -> None:
        await self._remove(*self._parse_id(ident))

    async def _remove(self, cal: Any, uid: str, recurrence: str) -> None:
        if not (cal.supported_features or 0) & CalendarEntityFeature.DELETE_EVENT:
            raise EngineError("kan_ikke_slette", "Den gamle avtalen må slettes i kalenderen den kommer fra.")
        await self._change(cal.async_delete_event(uid, recurrence_id=recurrence or None), "fjerne avtalen")

    async def _change(self, call: Awaitable[None], what: str) -> None:
        try:
            async with asyncio.timeout(20):
                await call
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Klarte ikke å %s: %s", what, err)
            raise EngineError("ikke_kontakt", f"Klarte ikke å {what}. Prøv igjen.") from err
        finally:
            self._forget_events()

    # ---------- vær ----------
    async def _weather(self) -> dict[str, Any]:
        entity = self.options.get(CONF_WEATHER) or next(iter(sorted(self.hass.states.async_entity_ids("weather"))), None)
        state = self.hass.states.get(entity) if entity else None
        if state is None or state.state in ("unavailable", "unknown"):
            return {"now": None, "hours": [], "days": []}

        async def get() -> dict[str, list[dict[str, Any]]]:
            raw: dict[str, list[dict[str, Any]]] = {}
            for kind, bit in (("hourly", 2), ("daily", 1), ("twice_daily", 4)):
                if not (state.attributes.get("supported_features", 0) & bit) or (kind == "twice_daily" and raw.get("daily")):
                    continue
                try:
                    res = await self._ask("weather", "get_forecasts", {"type": kind}, entity, answer=True)
                except EngineError:
                    continue
                raw[kind] = [{**f, "at": dt_util.as_local(at)} for f in res.get("forecast") or [] if (at := dt_util.parse_datetime(str(f.get("datetime"))))]
            unit = state.attributes.get("wind_speed_unit") or ""
            hours = forecast.hours(raw.get("hourly", []), unit, self.hass.config.country)
            return {"hours": hours, "days": forecast.days(raw.get("daily") or raw.get("twice_daily") or [], hours, dt_util.now().date())}
        found = await self._cached(f"weather-{entity}", WEATHER_SECONDS, get)
        temp, a = state.attributes.get("temperature"), state.attributes
        return {"now": {"temperature": temp, "condition": state.state, "wind": forecast.wind(a.get("wind_speed"), a.get("wind_speed_unit") or "", self.hass.config.country)} if temp is not None else None,
                "warm": forecast.is_fahrenheit(a.get("temperature_unit")), "rain_unit": a.get("precipitation_unit") or "mm", **found}

    # ---------- handleliste ----------
    async def _shopping(self) -> list[dict[str, Any]]:
        entity = self.options.get(CONF_SHOPPING)
        if not entity:
            return self.board.shopping
        try:
            res = await self._ask("todo", "get_items", {}, entity, answer=True)
        except EngineError:
            self.problems[entity] = f"Får ikke hentet {self.name(entity)}."
            return []
        self.problems.pop(entity, None)
        return [{"id": i.get("uid") or i["summary"], "name": i.get("summary") or "", "done": i.get("status") == "completed"} for i in res.get("items") or []]

    async def _shop_run(self, plan: list[tuple[str, Any, str]]) -> None:
        entity = self.options.get(CONF_SHOPPING)
        if not entity:
            self.board.shop_apply(plan)
            return
        for what, ident, text in plan:
            if what == "add":
                await self._ask("todo", "add_item", {"item": text}, entity)
            else:
                await self._ask("todo", "update_item", {"item": ident, **({"rename": text} if what == "edit" else {"status": "needs_action"})}, entity)

    async def _shop_remove(self, idents: list[str]) -> None:
        entity = self.options.get(CONF_SHOPPING)
        if not entity:
            self.board.shop_remove(idents)
        elif idents:
            await self._ask("todo", "remove_item", {"item": idents}, entity)

    async def _shop(self, name: str, b: dict[str, Any]) -> Any:
        """Handlingene på handlelista. Alle er like enten lista ligger her eller i Home Assistant."""
        board, now = self.board, await self._shopping()
        item = next((x for x in now if x["id"] == b.get("id")), None)
        if self.options.get(CONF_SHOPPING) in self.problems and name in ("add", "dinners", "left", "release"):  # uten lista vet vi ikke hva som står der
            raise EngineError("ingen_liste", "Får ikke hentet handlelista. Prøv igjen om litt.")
        if name == "left":
            return board.shop_left(now, b.get("dishes"), dt_util.now().date().isoformat())
        if name == "release":
            plan, gone = board.shop_release(now, b.get("dishes"), b.get("ids"), dt_util.now().date().isoformat())
            await self._shop_run(plan)
            await self._shop_remove(gone)
            return len(plan) + len(gone)
        if name in ("add", "dinners"):
            dish = str(b.get("for") or "")[:80]
            wanted = board.ingredients(b.get("from"), int(b.get("days") or 7)) if name == "dinners" else [
                (str(x), dish) for x in (b.get("items") if isinstance(b.get("items"), list) else [b.get("name") or ""])[:60]]
            plan = board.shop_plan(now, wanted, fill=name == "dinners" or bool(b.get("fill")))
            await self._shop_run(plan)
            return sum(p[0] in ("add", "done") for p in plan)
        if name == "clear":
            return await self._shop_remove([x["id"] for x in now if x["done"]])
        if name == "order":
            return board.shop_order(b.get("sections"))
        if item is None:
            raise EngineError("ukjent_vare", "Varen er ikke på lista lenger.")
        if name == "done":
            done, entity = bool(b.get("done")), self.options.get(CONF_SHOPPING)
            if entity:
                await self._ask("todo", "update_item", {"item": item["id"], "status": "completed" if done else "needs_action"}, entity)
            else:
                board.shop_done(item["id"], done)
            if done != item["done"]:
                board.shop_bought(item["name"], back=not done)
        elif name == "remove":
            await self._shop_remove([item["id"]])
        elif name == "edit":
            title = str(b.get("name") or "").strip()[:80]
            if not title:
                raise EngineError("mangler_navn", "Skriv hva varen heter.")
            await self._shop_run([("edit", item["id"], groceries.text(title, str(b.get("amount") or "").strip()[:20]))])
            board.shop_renamed(item["name"], title)
            board.shop_place(title, b.get("section"))
        else:
            raise EngineError("ukjent_handling", "Ukjent handling.")
        return None

    # ---------- hvem er hjemme ----------
    def _where(self, person: dict[str, Any]) -> tuple[bool | None, str | None]:
        tracker = person.get("tracker")
        if not tracker:  # står det ikke noe, brukes personen med samme navn
            tracker = next((s.entity_id for s in self.hass.states.async_all("person") if s.name.casefold() == person["name"].casefold()), None)
        state = self.hass.states.get(tracker) if tracker else None
        if state is None or state.state in ("unknown", "unavailable"):
            return None, None
        if state.state == "home":
            return True, None
        return False, None if state.state == "not_home" else state.state

    # ---------- barna ----------
    def waiting(self) -> list[dict[str, Any]]:
        """Det som venter på en voksen, eldste først."""
        now, out = dt_util.utcnow(), []
        for kid in self.mgr.kids.values():
            e = kid.engine
            rp = e.replay(now)
            for kind, part, ident in (("oppdrag", "subs", "sid"), ("sparing", "carries", "rid"), ("bok", "books", "bid")):
                for x in rp[part].values():
                    if x["status"] == "venter":
                        out.append({
                            "kind": kind, "id": x[ident], "kid": kid.key, "name": kid.name, "ts": x["ts"], "message": x.get("message", ""), "duplicate": bool(x.get("duplicate")), "photo": self.proof_url(x[ident]) if x.get("photo") else None,
                            "title": {"oppdrag": x.get("task_name"), "bok": x.get("title")}.get(kind) or f"Spare {x.get('minutes')} min til i morgen",
                            "minutes": x["minutes"] if kind == "oppdrag" and kid.screen_time else None,
                            "kr": x["kr"] if kind == "oppdrag" else e.settings["book_bonus_kr"] if kind == "bok" else None})
        return sorted(out, key=lambda x: x["ts"])

    def _kids(self, waiting: list[dict[str, Any]], parent: bool = False) -> list[dict[str, Any]]:
        now, out = dt_util.utcnow(), []
        for kid in self.mgr.kids.values():
            s = kid.engine.summary(now)
            out.append({
                "id": kid.key, "name": kid.name, "screen_time": s["screen_time"], "minutes": s["remaining_minutes"], "kr_today": s["kr_today"], "kr_week": s["kr_week_total"],
                "owed": s["kr_week_total"] - s["kr_paid_out_week"], "ready": sum(bool(t["available"]) for t in kid.engine.task_list(now)),
                "waiting": sum(x["kid"] == kid.key for x in waiting), **({"tasks": list(kid.engine.tasks.values())} if parent else {})})
        return out

    def dress(self, snap: dict[str, Any], kid: str | None = None) -> dict[str, Any]:
        """Utseende, dyr og farger til barnas sider og foreldresiden."""
        on, faces = bool(self.options.get(CONF_BOARD, False)), {p.get("kid"): p for p in self.board.people if p.get("kid")}
        info = {k["id"]: k for k in self._kids([])}
        for c in snap["children"]:
            p, k = faces.get(c["id"], {}), info.get(c["id"], {})
            c.update(avatar=p.get("avatar"), color=p.get("color"), ready=k.get("ready", 0), minutes=k.get("minutes", 0) if k.get("screen_time") else None, kr=k.get("kr_week", 0))
        return {**snap, "look": self.board.look(on, kid), "own_look": self.board.looks.get(kid or "", ""), "dark": self.hass.states.is_state("sun.sun", "below_horizon")}

    def _with_school(self, events: list[dict[str, Any]], first: date, days: int = 14) -> tuple[list[dict[str, Any]], list[str]]:
        return doubles.merge(events, [{**e, "editable": False} for e in self.board.school_events(first, days, dt_util.get_default_time_zone())], self.board.people)

    # ---------- det tavla får ----------
    async def month(self, first: str | None) -> dict[str, Any]:
        """Hele månedsarket i kalenderen: seks uker fra en mandag."""
        try:
            day = date.fromisoformat(str(first))
        except ValueError as err:
            raise EngineError("ugyldig_dag", "Ukjent uke.") from err
        day -= timedelta(days=day.weekday())
        if abs((day - dt_util.now().date()).days) > 800:
            raise EngineError("ugyldig_dag", "Så langt fram kan ikke tavla vise.")
        events, pickups, weather = await asyncio.gather(self._events(day, MONTH_DAYS), self._waste(day, MONTH_DAYS), self._weather())
        shown = trips.add(self.board, self._with_school(events, day, MONTH_DAYS)[0], weather["hours"])
        return {"first": day.isoformat(), "events": shown, "waste": pickups, "mail": self._mail_days(day, MONTH_DAYS)}

    async def state(self, week: str | None = None, parent: bool = False) -> dict[str, Any]:
        now = dt_util.now()
        monday = now.date() - timedelta(days=now.weekday())
        if week:
            try:
                monday = date.fromisoformat(week)
            except ValueError as err:
                raise EngineError("ugyldig_dag", "Ukjent uke.") from err
            if abs((monday - now.date()).days) > 800:
                raise EngineError("ugyldig_dag", "Så langt fram kan ikke tavla vise.")
        events, pickups, soon, weather, shopping, stops = await asyncio.gather(
            self._events(monday, 14), self._waste(monday, 14), self._waste(now.date(), 2), self._weather(), self._shopping(), self._stops(now))
        waiting = self.waiting()
        shown, hidden = self._with_school(events, monday)
        shown = trips.add(self.board, shown, weather["hours"])
        people = []
        for p in self.board.people:
            home, place = self._where(p)
            people.append({**{k: p.get(k) for k in ("id", "name", "avatar", "color", "photo", "kid", "school", "place")}, "home": home, "where": place, "away": {**stay.away(p, monday, 14), **stay.away(p, now.date(), 14), **stay.away_now(p, now)}, "supper": self._not_at_dinner(p, now.date()),
                           **({"calendars": p.get("calendars", []), "tracker": p.get("tracker"), "phone": p.get("phone"), "stay": p.get("stay"), "stays": stay.periods(p, now.date()) if p.get("stay") else [], "two_odd": stay.two_odd(p, now.date()), "auto_phone": [n.removeprefix("mobile_app_").replace("_", " ").capitalize() for n in self._phones_of({**p, "phone": None})]} if parent else {})})
        out = {
            **self.mgr.locale(), "now": now.isoformat(), "dark": self.hass.states.is_state("sun.sun", "below_horizon"), "people": people, "kids": self._kids(waiting),
            "events": shown,
            "travel": {k: {"name": x["name"], **{m: x[m] for m in places.MODES if m in x}} for k, x in self.board.places.items()}, "places_on": self.board.drive["places"], "travel_mode": self.board.drive["mode"], "waste": pickups, "pickup": soon, "bins_out": "dunker" in self.board.done.get((now.date() + timedelta(days=1)).isoformat(), []), "mail": self._mail_view(monday, now), "house": self._house_now(), "house_all": [{"id": r["id"], "name": r["name"], "kind": r["kind"], "ready": r.get("ready"), "asked": bool(r.get("asked"))} for r in self.board.house if r["kind"] not in house.OWN and self._anyone(r)], "stops": stops, "weather": weather, **self.board.shop_view(shopping), "waiting": len(waiting) + sum(bool(s["offer"]) for s in self.board.schools), "dinner_time": self.usual_dinner(), "cook_on": self.board.cook["on"], "cook_lead": self.board.cook["lead"],
            "pin": self.mgr.pin.has_pin, "calendar": bool(self._entities(CONF_CALENDARS)), **self.board.view(now)}
        out["control"] = {**out["control"], "dashboard": rooms.dashboard(self.board.control, self._dashboards(), self.hass.is_running)}
        if parent:
            ahead: dict[str, dict[str, str]] = {}
            for x in await self._waste(now.date(), 90):
                ahead.setdefault(x["kind"] if x["kind"] != "annet" else x["name"], x)
            out["voksen"] = {
                "tablets": tablets.view(self.board.tablets), "adult": {**self.board.adult, "people": adults.grown(self.board.people)}, "control": self._control_settings(), "central": self._central_settings(),
                "school": "skoleruta" if (self.hass.config.country or "NO") == "NO" else "openholidays" if self.hass.config.country in school.OPEN else None, "stops": self.board.stops, "address": self.address(),
                "waste": {"address": (a := self.board.waste["address"]) and {**a, "from": waste.WHO[waste.source_of(a["id"])]}, "plans": self.board.waste["plans"], "next": list(ahead.values()), "calendars": [self.name(e) for e in self._waste_calendars()], "sensors": [self.name(e) for e in self._entities(CONF_WASTE_SENSORS)],
                          "kinds": [{"id": k, "name": v[0], "color": self.board.waste["colors"].get(k) or v[1]} for k, v in ((k, waste.KINDS[k]) for k in waste.ORDER)], "lookup": (self.hass.config.country or "NO") == "NO",
                          "remind": {k: self.board.remind[k] for k in ("on", "time")}, "phones": self.mgr.phones()},
                "pictures": [{"id": i, "own": os.path.basename(p).startswith("tavle-")} for i, p in (await self._pictures()).items()],
                "waiting": waiting, "kids": self._kids(waiting, True), "problems": sorted(self.problems.values()),
                "calendars": [{"id": e, "name": self.name(e)} for e in self._entities(CONF_CALENDARS)],
                "all_calendars": self._all_calendars(), "hidden": hidden, "guide": self.board.guide, "feed": self._feed_view(),
                "schools": [{k: s[k] for k in ("id", "kind", "label", "people", "offer")} for s in self.board.schools],
                "house": self._house_view(), "mail": self._mail_settings(now.date()), "marks": self.board.marks, "count": self.board.count_view(dt_util.now().date()), "phone_list": self._phone_list(),
                "cook": {"on": self.board.cook["on"], "lead": self.board.cook["lead"], "phones": self.mgr.phones(), "missing": [p["name"] for p in self.board.people if not p.get("kid") and not self._phones_of(p)]},
                "drive": {**{k: v for k, v in self.board.drive.items() if k != "sent"}, "phones": self.mgr.phones(), "voice": bool(self.hass.states.async_entity_ids("tts")), "can_locate": [p["id"] for p in self.board.people if self._phones_of(p) and self._position(p)],
                          "lights": self._choices("light"), "speakers": self._choices("media_player")},
                "trackers": sorted(({"id": s.entity_id, "name": s.name} for s in self.hass.states.async_all("person")), key=lambda x: x["name"])}
        return out

    # ---------- styring ----------
    def _areas(self) -> list[dict[str, Any]]:
        """Områdene i Home Assistant, med etasje og målingene som er valgt for dem."""
        floors = fr.async_get(self.hass)

        def value(entity: str | None) -> Any:
            return s.state if entity and (s := self.hass.states.get(entity)) else None
        out = []
        for a in ar.async_get(self.hass).async_list_areas():
            floor = floors.async_get_floor(a.floor_id) if a.floor_id else None
            out.append({"id": a.id, "name": a.name, "floor": floor.name if floor else None, "level": floor.level if floor else None,
                        "temperature": value(getattr(a, "temperature_entity_id", None)), "humidity": value(getattr(a, "humidity_entity_id", None))})
        return out

    def _things(self, domains: tuple[str, ...], loose: bool = False, technical: bool = False) -> list[dict[str, Any]]:
        """Det som ligger i et område. Det som er skjult i Home Assistant, og det tekniske, tas aldri med. loose: bare det som mangler område. technical: bare det tekniske."""
        devices, out = dr.async_get(self.hass), []
        for e in er.async_get(self.hass).entities.values():
            if e.domain not in domains or e.hidden_by or e.disabled_by or e.platform == DOMAIN or bool(e.entity_category) != technical or not (state := self.hass.states.get(e.entity_id)):
                continue
            device = devices.async_get(e.device_id) if e.device_id else None
            area = e.area_id or (device.area_id if device else None)
            if bool(area) != loose:
                out.append({"id": e.entity_id, "domain": e.domain, "area": area, "name": state.name, "state": state.state, "attributes": state.attributes, "device": e.device_id, "changed": state.last_changed})
        return out

    def _machines(self) -> list[dict[str, Any]]:
        """Maskinene huset følger med på, i rommet de står i."""
        registry, devices, now, out = er.async_get(self.hass), dr.async_get(self.hass), dt_util.now(), []
        for rule in self.board.house:
            if rule["kind"] not in house.MACHINES or not rule["entity"] or not (e := registry.async_get(rule["entity"])):
                continue
            device = devices.async_get(e.device_id) if e.device_id else None
            if not (area := e.area_id or (device.area_id if device else None)):
                continue
            near = [{"id": x.entity_id, "name": s.name, "state": s.state, "unit": s.attributes.get("unit_of_measurement"), "device_class": s.attributes.get("device_class")}
                    for x in (er.async_entries_for_device(registry, e.device_id) if e.device_id else []) if x.domain == "sensor" and (s := self.hass.states.get(x.entity_id))]
            state = self.hass.states.get(rule["entity"])
            out.append({**house.machine(rule, house.minutes_left(near, now), bool(state) and state.state not in rooms.GONE), "area": area})
        return out

    async def _emptied(self, ident: str) -> None:
        before = {r["id"] for r in self.board.house if r.get("ready")}
        for r in self.board.house:
            if r["id"] == ident:
                house.settle(r)
        await self._house_changed(before, True)

    def _limits(self) -> dict[str, Any]:
        """Grensene for varme er lagret i celsius."""
        c = self.board.control
        return {**c, **{k: round(c[k] * 1.8 + 32) for k in ("min", "max")}} if self.hass.config.units.temperature_unit == "°F" else c

    def control_view(self) -> dict[str, Any]:
        if not self.board.control["on"]:
            raise EngineError("av", "Styring er slått av. En voksen slår det på under Foreldre.")
        return rooms.build(self._areas(), self._things(("light", "switch", "climate", "media_player", "lock", "cover", "binary_sensor", "sensor")), self._limits(), machines=self._machines())

    async def control_act(self, body: dict[str, Any], adult: bool = False) -> None:
        """Ett trykk på Styring. rooms.plan avgjør hva som er lov."""
        if body.get("do") == "tomt":  # alle som ser at maskinen er tømt, kan si fra
            view = self.control_view()
            if any(m["id"] == body.get("id") for r in view["rooms"] for m in r.get("machines", [])):
                await self._emptied(str(body["id"]))
            return
        await self._do(rooms.plan(self.control_view(), body, adult))

    async def _do(self, steps: list[tuple[str, str, dict[str, Any], list[str]]]) -> None:
        for domain, service, data, ids in steps:
            try:
                async with asyncio.timeout(15):
                    await self.hass.services.async_call(domain, service, {**data, "entity_id": ids}, blocking=True)
            except TimeoutError as err:
                raise EngineError("ikke_kontakt", f"{self.name(ids[0])} svarer ikke. Prøv igjen.") from err
            except Exception as err:  # noqa: BLE001 - integrasjonene bak kan svikte på alle måter
                _LOGGER.warning("%s.%s virket ikke for %s: %s", domain, service, ids, err)
                raise EngineError("ikke_kontakt", f"Får ikke kontakt med {self.name(ids[0])} nå.") from err

    # ---------- hjemmesentral ----------
    def _cameras(self) -> list[dict[str, str]]:
        """Kameraer kan være med uten område. Det som er skjult i Home Assistant, vises ikke."""
        c = self.board.central
        found = {x["id"]: x["name"] for loose in (False, True) for x in self._things(("camera",), loose)}
        off = set(c["hidden"]) if c["mode"] == "auto" else set(found) - set(c["shown"])
        return [{"id": i, "name": n} for i, n in sorted(found.items(), key=lambda x: x[1].casefold()) if i not in off]

    def _central_rooms(self) -> dict[str, Any]:
        if not self.board.central["on"]:
            raise EngineError("av", "Hjemmesentral er slått av. En voksen slår den på under Foreldre.")
        return central.view(self._areas(), self._things(central.DOMAINS), self.board.central, self._limits())

    async def central_view(self, known: bool) -> dict[str, Any]:
        """known: skjermen er logget inn i Home Assistant. Bare da får den se kameraene."""
        c, areas, things = self.board.central, self._areas(), self._things(central.DOMAINS)
        out = self._central_rooms()
        names = {a["id"]: a["name"] for a in areas if a["id"] not in c["rooms_off"]}
        want = central.chosen(areas, things, c)
        both = [*self._things(("sensor", "binary_sensor"), technical=True), *self._things(("sensor", "binary_sensor"))]
        cams = self._cameras() if c["camera"] else []
        return {**out, "events": central.events([e for e in things if e["id"] in want and e["area"] in names], names, dt_util.now(), self._started), "batteries": central.low_batteries([e for e in both if e["area"] in names]), "power": await self._power(),
                "cameras": cams if known else [], "camera_login": bool(cams) and not known, "pages_off": c["pages_off"], "corner": c["corner"]}

    async def _grid(self) -> dict[str, str]:
        """Målerne som er valgt i Energi i Home Assistant."""
        try:
            from homeassistant.components.energy.data import async_get_manager
            data = (await async_get_manager(self.hass)).data or {}
        except Exception:  # noqa: BLE001 - Energi er ikke satt opp, eller er bygget om
            return {}
        for s in data.get("energy_sources", []):
            if s.get("type") == "grid":
                flow = s.get("flow_from") or [{}]
                found = {"energy": s.get("stat_energy_from") or flow[0].get("stat_energy_from"), "power": s.get("stat_rate") or (s.get("power_config") or {}).get("stat_rate") or next((p.get("stat_rate") for p in s.get("power") or []), None)}
                return {k: v for k, v in found.items() if v and self.hass.states.get(v)}
        return {}

    async def _power(self) -> dict[str, Any] | None:
        """Forbruket nå, i dag og for hvert kvarter de siste tolv timene. Bare når huset måler strøm."""
        c, grid = self.board.central, await self._cached("central-grid", 600, self._grid)
        power, energy = (grid.get(k) if c[k] is None else c[k] for k in ("power", "energy"))
        state = self.hass.states.get(power) if power else None
        watt = rooms._number(state.state) if state else None
        if watt is not None and state.attributes.get("unit_of_measurement") == "kW":
            watt *= 1000

        async def past() -> dict[str, Any]:
            try:
                from homeassistant.components.recorder import get_instance
                from homeassistant.components.recorder.statistics import statistics_during_period
                now, midnight, points, today = dt_util.utcnow(), dt_util.as_utc(dt_util.start_of_local_day()), [], None
                job = get_instance(self.hass).async_add_executor_job
                if power:
                    res = await job(statistics_during_period, self.hass, now - timedelta(hours=12), None, {power}, "5minute", {"power": "W"}, {"mean"})
                    points = [(dt_util.utc_from_timestamp(x["start"]), x["mean"]) for x in res.get(power, []) if x.get("mean") is not None]
                if energy:
                    res = await job(statistics_during_period, self.hass, midnight, None, {energy}, "5minute", {"energy": "kWh"}, {"change"})
                    today = sum(x["change"] or 0 for x in res.get(energy, []) if x.get("change") is not None) if res.get(energy) else None
                return {"bars": central.bars(points, now), "today": None if today is None else round(today, 1)}
            except Exception as err:  # noqa: BLE001 - historikken er slått av, eller er bygget om
                _LOGGER.debug("Fant ikke strømhistorikken: %s", err)
                return {"bars": [], "today": None}
        if not power and not energy:
            return None
        old = await self._cached(f"central-power-{power}-{energy}", 300, past)
        return {"now": None if watt is None else round(watt), **old}

    async def central_act(self, body: dict[str, Any], adult: bool = False) -> None:
        await self._do(central.plan(self._central_rooms(), body, adult))

    async def camera(self, ident: str) -> bytes | None:
        """Ett bilde fra et kamera som er med. api.py slipper bare inn de som er logget inn."""
        c = self.board.central
        if not c["on"] or not c["camera"] or not any(x["id"] == ident for x in self._cameras()):
            return None
        from homeassistant.components.camera import async_get_image
        try:
            async with asyncio.timeout(12):
                return (await async_get_image(self.hass, ident, timeout=10)).content
        except Exception as err:  # noqa: BLE001 - kameraet kan svikte på alle måter
            _LOGGER.debug("Ikke noe bilde fra %s: %s", ident, err)
            return None

    def _central_settings(self) -> dict[str, Any]:
        def meters(kind: str) -> list[dict[str, str]]:
            registry = er.async_get(self.hass)
            return sorted(({"id": s.entity_id, "name": s.name} for s in self.hass.states.async_all("sensor") if s.attributes.get("device_class") == kind and not ((e := registry.async_get(s.entity_id)) and e.hidden_by)), key=lambda x: x["name"].casefold())
        return {**self.board.central, "meters": {"power": meters("power"), "energy": meters("energy")}}

    def central_find(self) -> dict[str, Any]:
        """Alt som kan være med, rom for rom, og det som mangler område i Home Assistant."""
        areas, things = self._areas(), self._things(central.DOMAINS)
        cams = {x["id"] for x in things if x["domain"] == "camera"}
        loose = self._things(central.DOMAINS, loose=True)
        found = [x for x in central.judge(areas, things, live=False) if x["kind"] != "kamera"]
        return {"areas": [{"id": a["id"], "name": a["name"], "floor": a["floor"], "things": [x for x in found if x["area"] == a["id"]]} for a in areas],
                "cameras": [{"id": x["id"], "name": x["name"]} for x in [*(e for e in things if e["id"] in cams), *(e for e in loose if e["domain"] == "camera")]],
                "loose": [{"id": x["id"], "name": x["name"], "kind": x["kind"]} for x in central.judge([], loose, live=False) if x["take"] and x["kind"] not in ("kamera", "maaling")][:100]}

    def _dashboards(self) -> list[dict[str, Any]]:
        """Dashbordene i Home Assistant, med navnet og tilgangen familien kan ha satt selv."""
        changed = self.hass.data.get("frontend_panels_config") or {}
        return rooms.dashboards([{"id": url, "kind": p.component_name, "title": changed.get(url, {}).get("title") or p.sidebar_title, "admin": changed.get(url, {}).get("require_admin", p.require_admin)}
                                 for url, p in (self.hass.data.get("frontend_panels") or {}).items()], self.mgr.tr("Oversikt"))

    def _control_settings(self) -> dict[str, Any]:
        switches: dict[str, list[dict[str, str]]] = {}
        for s in sorted(self._things(("switch",)), key=lambda x: x["name"].casefold()):
            switches.setdefault(s["area"], []).append({"id": s["id"], "name": s["name"]})
        return {**self.board.control, "dashboards": self._dashboards(), "ready": self.hass.is_running, "fahrenheit": self.hass.config.units.temperature_unit == "°F", "areas": [{"id": a["id"], "name": a["name"], "floor": a["floor"], "all": switches.get(a["id"], [])} for a in self._areas()]}

    def _choices(self, domain: str) -> list[dict[str, str]]:
        """Det familien kan velge mellom. Det som er skjult i Home Assistant, vises ikke."""
        registry = er.async_get(self.hass)
        return sorted(({"id": s.entity_id, "name": s.name} for s in self.hass.states.async_all(domain) if not ((e := registry.async_get(s.entity_id)) and e.hidden_by)), key=lambda x: x["name"].casefold())

    def address(self) -> str | None:
        """Den korte adressen til tavla på nettverket hjemme."""
        try:
            return get_url(self.hass, allow_external=False, allow_cloud=False) + "/tavla"
        except NoURLAvailableError:
            return None

    # ---------- skjermer uten innlogging ----------
    async def tablet_collect(self, secret: Any) -> str | None:
        async with self._lock:
            if key := self.pairing.collect(self.board.tablets, secret):
                await self.save()
        return key

    async def tablet_seen(self, tablet: dict[str, Any]) -> bool:
        """Sant første gang skjermen brukes en ny dag."""
        today = dt_util.now().date().isoformat()
        if tablet.get("seen") == today:
            return False
        tablet["seen"] = today
        await self.save()
        return True

    # ---------- det alle kan gjøre ----------
    async def act(self, name: str, b: dict[str, Any]) -> Any:
        board = self.board
        if name == "event":
            return await self.save_event(b)
        if name == "event/delete":
            return await self.delete_event(b.get("id"))
        if name in ("house/ready", "house/skip"):  # alle kan si fra. Belønningen må en voksen godkjenne uansett
            return await self._set_house(str(b.get("id")), name == "house/ready")
        if name == "place/search":
            return await self._place_search(b.get("text"))
        if name == "place/travel":
            return await self._travel(b.get("place"), str(b.get("mode") or self.board.drive["mode"]), b.get("start"))
        if name == "recipe/fetch":
            board.own_dinner(b.get("date"))
            return await self._recipe(b)
        async with self._lock:
            if name == "dinner/time":
                board.set_dinner_time(b.get("date"), b.get("at"), bool(b.get("weekly")), self.usual_dinner())
            elif name == "dish/minutes":
                board.set_minutes(b.get("id"), b.get("minutes"))
            elif name == "dinner/cook":
                board.set_cook(b.get("date"), b.get("cook"))
            elif name == "dinner":
                board.own_dinner(b.get("date"))
                board.set_dinner(b.get("date"), b.get("name"), b.get("cook"))
                if b.get("items") is not None and str(b.get("name") or "").strip():
                    board.save_dish(b["name"], b["items"])
                if b.get("minutes") is not None and (made := board.dinners.get(str(b.get("date")))):
                    board.set_minutes(made["dish"], b["minutes"])
            elif name == "dish":
                board.save_dish(b.get("name"), b.get("items"), b.get("id"))
            elif name == "dish/delete":
                board.delete_dish(b.get("id"))
                await self.hass.async_add_executor_job(self._write_photo, f"rett-{self._dish_id(b)}", None)
            elif name == "recipe/portions":
                board.set_portions(b.get("id"), b.get("want"))
            elif name == "remember":
                board.save_remember(b)
            elif name == "adult":
                adults.save(board.adult_tasks, b, board.people, dt_util.now().date())
            elif name == "adult/delete":
                board.adult_tasks = [t for t in board.adult_tasks if t["id"] != b.get("id")]
            elif name == "adult/done":
                now = dt_util.now()
                if task := adults.tick(board.adult_tasks, b.get("id"), b.get("done"), b.get("by"), board.people, now.date()):
                    await self._log_adult(adults.event(task["id"], task["text"], task["by"], bool(task["at"]), now))
            elif name == "house/done":
                now = dt_util.now()
                if rule := house.tick(board.house, b.get("id"), b.get("done"), b.get("by"), self._cards(), now):
                    await self._log_adult(adults.event(rule["id"], rule["task"], b.get("by"), bool(rule.get("done")), now))
            elif name == "remember/delete":
                board.delete_remember(b.get("id"))
            elif name == "trip":
                trips.save(board, b)
            elif name == "trip/driver":
                trips.set_driver(board, b)
            elif name == "trip/gone":
                board.tick(str(b.get("start"))[:10], trips.token(trips.occasion(b)), b.get("gone", True))
            elif name == "remember/done":
                board.tick(b.get("date"), b.get("id"), b.get("done"))
            elif name == "message":
                await self._message(b)
            elif name == "message/delete":
                board.remove_message(b.get("id"))
            elif name.startswith("shop/"):
                added = await self._shop(name[5:], b)
                await self.save()
                return added
            else:
                raise EngineError("ukjent_handling", "Ukjent handling.")
            await self.save()
        return None

    # ---------- det de voksne har gjort ----------
    async def _log_adult(self, event: dict[str, Any]) -> None:
        """Kalles med låsen. Er disken full, skal oppgaven likevel kunne krysses av."""
        if event["type"] == "adult_done" and not self.board.adult.get("log", True):  # et angret trykk fra før den ble slått av, skal fortsatt bort
            return
        try:
            await self.hass.async_add_executor_job(history.append, self.adult_log, [event])
        except OSError as err:
            _LOGGER.warning("Fikk ikke lagret historikken til de voksne: %s", err)

    async def adult_history(self, limit: int) -> dict[str, Any]:
        people = list(self.board.people)
        async with self._lock:
            return await self.hass.async_add_executor_job(lambda: adults.history(history.read(self.adult_log), people, max(1, limit)))

    # ---------- oppskrifter ----------
    @staticmethod
    def _dish_id(b: dict[str, Any]) -> str:
        ident = str(b.get("id") or "")
        if not re.fullmatch(r"[0-9a-f]{8}", ident):  # blir en del av et filnavn
            raise EngineError("ukjent_rett", "Fant ikke oppskriften.")
        return ident

    async def _recipe(self, b: dict[str, Any]) -> str:
        """Fra en lenke, eller fra tekst som er limt inn. Gir id-en til retten."""
        text = str(b.get("text") or "").strip()[:recipes.MAX_INPUT]
        if not text:
            raise EngineError("mangler_tekst", "Lim inn en lenke eller en oppskrift først.")
        url = recipes.link(text)
        if url:
            page, url, charset = await fetch(url, 4_000_000)
            found = await self.hass.async_add_executor_job(recipes.from_page, page.decode(charset, "replace"), url)
            if not found or not found["name"]:
                raise EngineError("ingen_oppskrift", "Fant ingen oppskrift på den siden. Kopier teksten på siden og lim den inn her i stedet.")
        else:
            found = await self.hass.async_add_executor_job(recipes.from_text, text)
            if not found or not found["lines"]:
                raise EngineError("ingen_oppskrift", "Fant ingen ingredienser i teksten. Sett hver ingrediens på sin egen linje.")
            found["name"] = found["name"] or self.mgr.tr("Oppskrift")
        photo = None
        if found["picture"]:
            try:
                raw = (await fetch(found["picture"], 12_000_000))[0]
                photo = await self.hass.async_add_executor_job(pictures.shrink, raw, "rett")
            except EngineError:
                _LOGGER.debug("Fikk ikke bildet til oppskriften")
        async with self._lock:
            dish = self.board.add_recipe(found, b.get("date"), self._dish_id(b) if b.get("id") else None)
            await self.hass.async_add_executor_job(self._write_photo, f"rett-{dish['id']}", photo)
            if photo:
                self.board.recipes[dish["id"]]["photo"] = f"{time.time_ns():x}"
            await self.save()
        return dish["id"]

    async def recipe_photo(self, ident: str) -> bytes | None:
        return await self._read_photo(f"rett-{ident}") if (self.board.book.get(ident) or {}).get("photo") else None

    # ---------- middager fra Mealie ----------
    def _mealie_entry(self) -> ConfigEntry | None:
        """Oppsettet familien har valgt. Er det slettet, gjelder familiens egne middager igjen."""
        ident = self.options.get(CONF_MEALIE)
        entry = self.hass.config_entries.async_get_entry(ident) if ident else None
        entry = entry if entry and entry.domain == mealie.DOMAIN else None
        self.board.use_mealie(entry.entry_id if entry else None)
        return entry

    def _tick_mealie(self) -> None:
        entry = self._mealie_entry()
        if entry is None:
            self.problems.pop("mealie", None)
        elif "mealie" not in self._running and self._mealie_next <= time.monotonic() and (self.hass.is_running or entry.state is ConfigEntryState.LOADED):
            self._background("mealie", self._mealie_fetch(entry))

    async def _mealie_ask(self, service: str, entry: ConfigEntry, **data: Any) -> dict[str, Any]:
        return await self.hass.services.async_call(mealie.DOMAIN, service, {"config_entry_id": entry.entry_id, **data}, blocking=True, return_response=True) or {}

    async def _mealie_fetch(self, entry: ConfigEntry) -> None:
        """Hent planen, og oppskriftene som er nye eller kan være endret. Svarer ikke Mealie, blir det som sist ble hentet, stående."""
        today, board = dt_util.now().date(), self.board
        try:
            raw = await self._mealie_ask("get_mealplan", entry, start_date=(today - timedelta(days=mealie.BACK)).isoformat(), end_date=(today + timedelta(days=mealie.AHEAD)).isoformat())
            days, found = mealie.plan(entry.entry_id, raw.get("mealplan"))
        except Exception as err:  # noqa: BLE001 - integrasjonen kan svikte på alle måter, også før den er startet
            self._mealie_next = time.monotonic() + mealie.RETRY
            self.problems["mealie"] = "Får ikke kontakt med Mealie. Tavla viser planen som sist ble hentet."
            async with self._lock:
                if board.mealie["ok"]:
                    _LOGGER.warning("Mealie svarte ikke: %s", err)
                    board.mealie["ok"] = False
                    await self.save()
            return
        fetched, photos = {}, {}
        for ident, one in found.items():
            due, mark = self._mealie_read.get(ident, (0.0, ""))
            if due > time.monotonic() and mark == one["mark"] and ident in board.mealie["recipes"]:
                continue
            try:
                got = await self.hass.async_add_executor_job(mealie.recipe, (await self._mealie_ask("get_recipe", entry, recipe_id=one["recipe_id"])).get("recipe"))
            except Exception as err:  # noqa: BLE001 - én oppskrift som ikke kan leses, skal ikke ta med seg resten av planen
                _LOGGER.debug("Fikk ikke oppskriften fra Mealie: %s", err)
                continue
            if not got:
                continue
            old = board.mealie["recipes"].get(ident, {})
            if got["image"] and (old.get("image") != got["image"] or not old.get("photo")):
                if photo := await self._mealie_photo(entry, ident, one["recipe_id"]):
                    photos[ident] = photo
                else:  # det gamle bildet blir stående, og det prøves igjen neste gang oppskriften leses
                    got["image"] = old.get("image")
            fetched[ident] = got
            self._mealie_read[ident] = (time.monotonic() + mealie.RECIPE_SECONDS, one["mark"])
        async with self._lock:
            before = board.mealie
            if before["entry"] != entry.entry_id or not board.from_mealie:  # valget ble endret imens
                return
            board.mealie = mealie.merge(before, entry.entry_id, dt_util.now().isoformat(timespec="seconds"), days, found, fetched, photos)
            self._mealie_next = time.monotonic() + mealie.SECONDS
            self.problems.pop("mealie", None)
            for gone in set(before["recipes"]) - set(board.mealie["recipes"]):
                await self.hass.async_add_executor_job(self._write_photo, f"rett-{gone}", None)
            # Klokkeslettet skal overleve en omstart, men det trengs ikke en skriving hvert andre minutt for det
            if not mealie.same(before, board.mealie) or self._mealie_saved <= time.monotonic():
                self._mealie_saved = time.monotonic() + 900
                await self.save()

    async def _mealie_photo(self, entry: ConfigEntry, ident: str, recipe_id: str) -> str | None:
        """Integrasjonen har ikke noe for bilder. De hentes derfor fra adressen den er satt opp med, og vises gjennom Home Assistant."""
        if not (url := mealie.picture(entry.data.get("host"), recipe_id)):
            return None
        try:
            async with async_get_clientsession(self.hass, verify_ssl=entry.data.get("verify_ssl", True)).get(url, timeout=aiohttp.ClientTimeout(total=20)) as r:
                r.raise_for_status()
                raw = b""
                async for part in r.content.iter_chunked(65536):
                    raw += part
                    if len(raw) > 12_000_000:
                        return None
            small = await self.hass.async_add_executor_job(pictures.shrink, raw, "rett")
            if small is None:
                return None
            await self.hass.async_add_executor_job(self._write_photo, f"rett-{ident}", small)
        except (aiohttp.ClientError, TimeoutError, OSError, ValueError) as err:
            _LOGGER.debug("Fikk ikke bildet fra Mealie: %s", err)
            return None
        return f"{time.time_ns():x}"

    # ---------- beskjeder ----------
    async def _message(self, b: dict[str, Any]) -> None:
        if b.get("phone"):  # sjekkes først, så et nytt forsøk ikke gir to like beskjeder
            if not self.mgr.phones():
                raise EngineError("ingen_telefon", "Ingen telefoner er valgt for varsler. Velg «Bare på tavla», eller velg telefoner i innstillingene til Familie-oppdrag.")
            if time.monotonic() - self._sent < 5:  # et barn som trykker mange ganger, skal ikke fylle telefonene
                raise EngineError("vent", "Vent noen sekunder før du sender en til.")
        m = self.board.add_message(dt_util.now(), b.get("text"), b.get("who"), int(b.get("days") or 1))
        if not b.get("phone"):
            return
        self._sent = time.monotonic()
        await self.mgr.tell({"title": f"{m['who']} på tavla" if m["who"] else "Beskjed fra tavla", "message": m["text"], "data": {
            "tag": f"fo_beskjed_{m['id']}", "url": "/familietavla", "clickAction": "/familietavla",
            "actions": [{"action": f"FO_SVAR_{m['id']}", "title": "Svar", "behavior": "textInput", "textInputButtonTitle": "Send", "textInputPlaceholder": "Svaret kommer på tavla"}]}})

    async def reply(self, text: Any, user_id: str | None) -> None:
        """Svar skrevet rett i varselet, eller sendt med en handling i Home Assistant."""
        async with self._lock:
            self.board.add_message(dt_util.now(), text, await self.mgr.user_name(user_id) if user_id else None, 2)
            await self.save()

    async def write(self, text: Any, who: Any, days: int) -> None:
        async with self._lock:
            self.board.add_message(dt_util.now(), text, who, days)
            await self.save()

    # ---------- valg av kalender, rett fra tavla ----------
    def _all_calendars(self) -> list[dict[str, Any]]:
        """Alle kalendere i Home Assistant, og hva som synker med telefonen."""
        registry, chosen, private = er.async_get(self.hass), self._entities(CONF_CALENDARS), self._entities(CONF_PRIVATE)
        skip, out = set(self._waste_calendars()), []
        for state in sorted(self.hass.states.async_all("calendar"), key=lambda s: s.name.casefold()):
            entity = state.entity_id
            if entity in skip and entity not in chosen:
                continue
            entry, cal = registry.async_get(entity), self._calendar(entity)
            can = (cal.supported_features or 0) if cal else 0
            out.append({"id": entity, "name": state.name, "on": entity in chosen, "private": entity in private, "from": entry.platform if entry else "",
                        "add": bool(can & CalendarEntityFeature.CREATE_EVENT), "change": bool(can & CalendarEntityFeature.DELETE_EVENT)})
        return out

    def _entry(self) -> ConfigEntry:
        return self.hass.config_entries.async_entries(DOMAIN)[0]

    def _choose_calendars(self, b: dict[str, Any]) -> None:
        known = {s.entity_id for s in self.hass.states.async_all("calendar")} | set(self._entities(CONF_CALENDARS))
        picked = [e for e in dict.fromkeys(b.get("calendars") or []) if e in known]
        self.options = {**self.options, CONF_CALENDARS: picked, CONF_PRIVATE: [e for e in b.get("private") or [] if e in picked]}
        self._forget_events()
        for gone in [k for k in self.problems if k.startswith("calendar.") and k not in picked]:
            del self.problems[gone]
        # Tavla bruker valget med en gang, så integrasjonen trenger ikke starte på nytt (se _reload i __init__.py)
        self.quiet = True
        if not self.hass.config_entries.async_update_entry(self._entry(), options=self.options):
            self.quiet = False

    async def _new_calendar(self, name: str) -> None:
        """Den innebygde kalenderen, uten at familien må innom innstillingene."""
        if not name:
            raise EngineError("mangler_navn", "Skriv hva kalenderen skal hete.")
        try:
            flow = await self.hass.config_entries.flow.async_init("local_calendar", context={"source": "user"})
            done = await self.hass.config_entries.flow.async_configure(flow["flow_id"], {"calendar_name": name, "import": "create_empty"})
        except Exception as err:  # noqa: BLE001 - skjemaet tilhører en annen integrasjon og kan endre seg
            _LOGGER.warning("Klarte ikke å lage kalender: %s", err)
            raise EngineError("ikke_kontakt", "Klarte ikke å lage kalenderen. Legg til «Lokal kalender» i Home Assistant i stedet.") from err
        entry = done.get("result")
        if done.get("type") != "create_entry" or entry is None:
            raise EngineError("navn_brukt", "Det finnes alt en kalender med det navnet.")
        entity = None
        for _ in range(20):  # den er som regel klar med en gang
            entity = next((e.entity_id for e in er.async_entries_for_config_entry(er.async_get(self.hass), entry.entry_id) if e.domain == "calendar"), None)
            if entity and self.hass.states.get(entity):
                break
            await asyncio.sleep(.25)
        if entity is None:
            raise EngineError("ikke_kontakt", "Kalenderen er laget. Vent litt, og velg den i lista.")
        self._choose_calendars({"calendars": [*self._entities(CONF_CALENDARS), entity], "private": self._entities(CONF_PRIVATE)})

    # ---------- abonnement til telefonen ----------
    def _feed_view(self) -> dict[str, Any]:
        f = self.board.feed
        out = {"on": f["on"], "parts": f["parts"], "home": None, "away": None}
        if f["on"] and f["token"]:
            path = f"/api/familie_oppdrag/kalender/{f['token']}.ics"
            for key, extra in (("home", {"allow_external": False, "allow_cloud": False}), ("away", {"allow_internal": False, "require_ssl": True, "allow_ip": False})):
                try:
                    out[key] = get_url(self.hass, **extra) + path
                except NoURLAvailableError:
                    pass
        return out

    async def feed_text(self, token: str) -> str | None:
        """Kalenderfila, eller ingenting hvis lenken er feil eller slått av."""
        f, tr, tz = self.board.feed, self.mgr.tr, dt_util.get_default_time_zone()
        if not f["on"] or not f["token"] or not secrets.compare_digest(f["token"].encode(), token.encode()):
            return None
        now = dt_util.now()
        today, parts, items = now.date(), f["parts"], []
        names = {p["id"]: p["name"] for p in self.board.people}

        def title(text: str, people: list[str]) -> str:
            who = [names[i] for i in people if i in names]
            return text if not who or len(who) == len(names) else f"{text}, {' og '.join(who) if tr.lang in ('nb', 'da') else ' & '.join(who)}"
        if {"skole", "fri"} & set(parts):
            for e in self.board.school_events(today - timedelta(days=7), 100, tz):
                if e.get("school") and "skole" in parts:
                    items.append({"kind": "skole", "title": title(tr(e["title"]), e["people"]), "start": datetime.fromisoformat(e["start"]), "end": datetime.fromisoformat(e["end"])})
                elif (e.get("red") or e.get("mark")) and "fri" in parts:
                    items.append({"kind": "fri", "title": tr(e["title"]), "start": date.fromisoformat(e["start"]), "end": date.fromisoformat(e["end"])})
        if "fri" in parts:
            pupils = [p["id"] for p in self.board.people if p.get("school")]
            for x in self.board.free_without_red():
                if x["last"] >= (today - timedelta(days=30)).isoformat():
                    items.append({"kind": "fri", "title": title(tr(x["name"]), x["people"] or pupils), **feed.whole_days(x["first"], x["last"])})
        if "middag" in parts:
            for day, d in self.board.planned().items():
                if day >= (today - timedelta(days=7)).isoformat():
                    start = datetime.combine(date.fromisoformat(day), clock.fromisoformat(self.board.dinner_time(day, self.usual_dinner())), tz)
                    items.append({"kind": "middag", "title": f"{tr('Middag')}: {d['name']}", "start": start, "end": start + timedelta(hours=1)})
        if "avfall" in parts:
            for x in await self._waste(today, 90):
                items.append({"kind": "avfall", "title": tr(f"{x['name']} hentes"), **feed.whole_days(x["date"], x["date"])})
        return feed.build(tr("Familietavla"), items, now)

    # ---------- neste skolerute ----------
    async def _fetch_open(self, place: Any) -> list[dict[str, Any]]:
        today, country, head = dt_util.now().date(), self.hass.config.country, transport.HEADERS[transport.TRANSITOUS]
        out = school.read_open(await self._get(school.holidays(country, place, today), head, "openholidaysapi.org"), today)
        red = await self._get(school.holidays(country, place, today, "PublicHolidays"), head, "openholidaysapi.org")
        self.board.red = {**{d: n for d, n in self.board.red.items() if d >= (today - timedelta(days=30)).isoformat()}, **school.read_public(red, place)}
        return out

    async def _school_check(self) -> None:
        """Én gang i uka: har det kommet en ny skolerute? Foreldrene får beskjed, og bestemmer selv om den skal legges inn."""
        fresh = []
        for s in list(self.board.schools):
            try:
                items = await (self._fetch_open(s["place"]) if s["kind"] == "land" else self._fetch_school(s["place"], s["kind"] == "fylke"))
            except EngineError as err:
                _LOGGER.info("Fikk ikke sett etter ny skolerute for %s: %s", s["label"], err.message)
                self._school_next = time.monotonic() + 86_400
                continue
            async with self._lock:
                if self.board.offer_school(s["id"], items):
                    fresh.append(s["label"])
        async with self._lock:
            await self.save()
        if fresh:
            await self.mgr.tell({"title": "Ny skolerute", "message": "Nye ferier og fridager er klare. Se over og legg dem inn på tavla, under Foreldre.",
                                 "data": {"tag": "fo_skolerute", "url": "/familietavla", "clickAction": "/familietavla"}})

    # ---------- hvem kjører, og når må dere gå ----------
    async def _agenda(self, first: date) -> list[dict[str, Any]]:
        """Avtalene for denne uka og den neste, med sjåfør og tid. Lista er den samme som tavla viser, så kalenderen spørres ikke to ganger."""
        monday = first - timedelta(days=first.weekday())
        events, weather = await asyncio.gather(self._events(monday, 14), self._weather())
        return trips.add(self.board, self._with_school(events, monday)[0], weather["hours"])

    async def _tick_trips(self, now: datetime) -> None:
        before, self._left = self._left, now
        if any(t.get("walk") is not None for t in self.board.trips.values()) and now - before < timedelta(minutes=10):
            for phase, e in trips.leaving(self.board, await self._agenda(now.date()), before, now):
                await self._signal(phase, e)
        if now - before < timedelta(minutes=10):
            await self._tick_located(before, now)
        if trips.remind_due(self.board, now):
            self.board.drive["sent"] = now.date().isoformat()
            await self.save()
            await self._ask_drivers(now)

    def _names(self, ids: list[str]) -> str:
        names = [p["name"] for p in self.board.people if p["id"] in ids]
        return "" if len(names) == len(self.board.people) else names[0] if len(names) == 1 else ", ".join(names[:-1]) + " og " + names[-1] if names else ""

    def usual_dinner(self) -> str:
        return str(self.options.get(CONF_DINNER_TIME) or "17:00")[:5]

    async def _ask_drivers(self, now: datetime) -> int:
        """Kvelden før: ett varsel for hver tur ingen har tatt, med en knapp for å ta den."""
        open_ = trips.open_trips(await self._agenda(now.date()), now.date() + timedelta(days=1))[:5]
        self._asked = {trips.token(trips.occasion(e)): e for e in open_}
        for key, e in zip(self._asked, open_, strict=True):
            t, title = e["trip"], trips.headline(e["title"], self._names(e["people"]))
            free = not t["who"]
            await self.mgr.tell({
                "title": title,
                "message": f"I morgen kl. {e['start'][11:16]}. Ingen har sagt at de kjører." if free else f"I morgen kl. {e['start'][11:16]}. {t['name']} skal også på {t['clash'][0]}.",
                "data": {"tag": f"fo_kjor_{key}", "url": "/familietavla", "clickAction": "/familietavla", "actions": [{"action": f"FO_KJOR_{key}", "title": "Jeg kjører"}]}})
        return len(open_)

    async def take_trip(self, key: str, user_id: str | None) -> None:
        """Noen trykket «Jeg kjører» på telefonen."""
        e = self._asked.get(key)
        if e is None:  # Home Assistant kan ha startet på nytt siden varselet kom
            e = next((x for x in await self._agenda(dt_util.now().date()) if trips.token(trips.occasion(x)) == key), None)
        if e is None:
            raise EngineError("ukjent_avtale", "Fant ikke avtalen.")
        name = await self.mgr.user_name(user_id)
        mine = {s.entity_id for s in self.hass.states.async_all("person") if user_id and s.attributes.get("user_id") == user_id}
        person = next((p for p in self.board.people if p.get("tracker") in mine), None) or next((p for p in self.board.people if p["name"].casefold() in (name.casefold(), name.split(" ")[0].casefold())), None)
        async with self._lock:
            trips.set_driver(self.board, {**e, "who": person["id"]} if person else {**e, "who": "other", "name": self.mgr.tr("En voksen") if name == "forelder" else name})
            await self.save()
        await self.mgr.tell({"message": "clear_notification", "data": {"tag": f"fo_kjor_{key}"}})

    # ---------- huset følger med ----------
    def _watch(self) -> None:
        """Lytt på det familien har valgt. Strømmålere sjekkes også hvert halve minutt, siden de kan stå stille på samme tall."""
        self.close()
        self._set_ready()
        if entities := [r["entity"] for r in self.board.house if r["entity"]]:
            async def changed(event: Event) -> None:
                await self._read_house(event.data["entity_id"])
            self._watching = async_track_state_change_event(self.hass, entities, changed)

    def _set_ready(self) -> None:
        ready = {r["id"] for r in self.board.house if r.get("ready") and not r.get("adults")}
        for kid in self.mgr.kids.values():
            kid.engine.ready = ready if self._kid_here(kid.key) else set()

    def _not_at_dinner(self, person: dict[str, Any], today: date) -> list[str]:
        """Dagene et barn med to hjem ikke er her når dere spiser."""
        if not person.get("stay"):
            return []
        days = [today + timedelta(days=n) for n in range(-7, 21)]
        return [d.isoformat() for d in days if not stay.here_at(person, d, clock.fromisoformat(self.board.dinner_time(d.isoformat(), self.usual_dinner())))]

    def _kid_here(self, key: str) -> bool:
        person = next((p for p in self.board.people if p.get("kid") == key), None)
        return person is None or stay.here_at(person, (now := dt_util.now()).date(), now.time())

    def _takers(self, ident: str) -> list[tuple[Any, dict[str, Any]]]:
        """Barna som kan ta oppdraget i dag."""
        return [(kid, t) for kid, t in self._house_tasks(ident) if t["active"] and self._kid_here(kid.key)]

    def _cards(self) -> list[str]:
        return adults.cards(self.board.adult, self.board.people)

    def _anyone(self, rule: dict[str, Any]) -> bool:
        """Om noen kan ta det, barn eller voksne."""
        return bool(self._takers(rule["id"]) or house.takers(rule, self._cards()))

    def _house_tasks(self, ident: str) -> list[tuple[Any, dict[str, Any]]]:
        return [(kid, t) for kid in self.mgr.kids.values() for t in kid.engine.tasks.values() if t.get("when") == ident]

    async def _read_house(self, entity: str | None = None) -> None:
        now, before, changed = dt_util.now(), {r["id"] for r in self.board.house if r.get("ready")}, False
        for rule in self.board.house:
            if not rule["entity"] or (entity and rule["entity"] != entity) or not (state := self.hass.states.get(rule["entity"])):
                continue
            unit = state.attributes.get("unit_of_measurement")
            changed |= house.step(rule, house.read(rule, state.state, unit), now, unit in ("W", "kW"))
        await self._house_changed(before, changed)

    async def _tick_house(self, now: datetime) -> None:
        self._set_ready()  # et barn kan ha kommet eller dratt siden i går
        await self._read_house()
        await self._tick_mail(now)
        if rule := next((r for r in self.board.house if r["kind"] == "avfall"), None):
            before = {r["id"] for r in self.board.house if r.get("ready")}
            await self._house_changed(before, house.bins(rule, [x["date"] for x in await self._waste(now.date(), 2)], now))

    async def _tick_mail(self, now: datetime) -> None:
        if rule := next((r for r in self.board.house if r["kind"] == "post"), None):
            before = {r["id"] for r in self.board.house if r.get("ready")}
            await self._house_changed(before, house.post(rule, self._mail_days(now.date(), 1), now))

    async def _house_changed(self, before: set[str], changed: bool) -> None:
        if not changed:
            return
        tell = []
        for rule in self.board.house:
            who = [(kid.name, t["name"]) for kid, t in self._takers(rule["id"])]
            if rule.get("asked") and not (who and self.mgr.phones()):  # ingen å spørre, eller ingen som kan få det
                rule.update(ready=rule["asked"] if who else None, asked=None)
            if rule.get("asked") == rule.get("told"):
                continue
            tag = f"fo_huset_{rule['id']}"
            if rule.get("asked"):
                names = [n for n, _ in who]
                tell.append({
                    "title": rule["name"] if rule["kind"] in ("annet", *house.OWN) else f"{rule['name']} er ferdig",
                    "message": f"Skal «{who[0][1]}» legges ut til {', '.join(names[:-1]) + ' og ' + names[-1] if len(names) > 1 else names[0]}?",
                    "data": {"tag": tag, "group": "familie_oppdrag", "url": "/familietavla", "clickAction": "/familietavla",
                             "actions": [{"action": f"FO_HUS_{rule['id']}", "title": "Legg ut"}, {"action": f"FO_HUN_{rule['id']}", "title": "Ikke nå", "destructive": True}]}})
            else:
                tell.append({"message": "clear_notification", "data": {"tag": tag}})
            rule["told"] = rule.get("asked")
        self._set_ready()
        await self.save()
        for data in tell:
            await self.mgr.tell(data)
        for rule in self.board.house:
            if rule.get("ready") and rule["id"] not in before:
                self.hass.bus.async_fire(f"{DOMAIN}_huset", {"name": rule["name"], "kind": rule["kind"], "entity_id": rule["entity"],
                                                            "tasks": [{"child": kid.name, "task": t["name"]} for kid, t in self._takers(rule["id"])],
                                                            "adults": [{"name": p["name"], "task": rule["task"]} for p in self.board.people if p["id"] in house.takers(rule, self._cards())]})
        self.mgr.notify_listeners()

    async def _on_task(self, kid: Any, ev: dict[str, Any]) -> None:
        """Den første som melder oppdraget, tar det. Sendes det tilbake, venter det på noen igjen."""
        if ev["type"] in ("task_submitted", "task_rejected"):
            sub = ev if ev["type"] == "task_submitted" else next((e for e in reversed(kid.engine.events) if e["type"] == "task_submitted" and e["sid"] == ev["sid"]), {})
            when = (kid.engine.tasks.get(sub.get("task_id", "")) or {}).get("when")
            if rule := next((r for r in self.board.house if when and r["id"] == when), None):
                rule["ready"] = None if ev["type"] == "task_submitted" else dt_util.now().isoformat()
                rule["full"] = rule["ready"] if rule["kind"] in house.MACHINES else None
                self._set_ready()
                await self.save()
        if ev["type"] in ("task_approved", "task_rejected"):
            await self.drop_proof(ev["sid"])

    def _house_now(self) -> list[dict[str, Any]]:
        """Det som venter på noen nå, og som et barn har fått som oppdrag. Dunkene står på tavla fra før."""
        return [{"id": r["id"], "name": r["name"], "kind": r["kind"]} for r in self.board.house if r.get("ready") and r["kind"] not in house.OWN and bool(self._takers(r["id"]))]

    def _house_view(self) -> dict[str, Any]:
        registry = er.async_get(self.hass)
        states = [{"id": s.entity_id, "name": s.name, "state": s.state, "unit": s.attributes.get("unit_of_measurement"), "device_class": s.attributes.get("device_class")}
                  for s in self.hass.states.async_all(("sensor", "binary_sensor", "input_boolean", "switch")) if not ((e := registry.async_get(s.entity_id)) and (e.hidden_by or e.platform == DOMAIN))]  # tavlas egne sensorer har ikke noe her å gjøre
        rules = [{"id": r["id"], "kind": r["kind"], "name": r["name"], "entity": r["entity"], "ready": r.get("ready") if self._anyone(r) else None, "asked": r.get("asked"), "ask": bool(r.get("ask")), "running": bool(r.get("run")), "missing": bool(r["entity"]) and self.hass.states.get(r["entity"]) is None,
                  "kids": [kid.key for kid, _ in self._house_tasks(r["id"])], "adults": r.get("adults") or [], "task": r.get("task")} for r in self.board.house]
        return {"rules": rules, "kinds": [{"id": k, "name": v["name"], "task": v["task"], "choices": [] if k in house.OWN else house.suggest(k, states)[:80]} for k, v in house.KINDS.items()], "phones": self.mgr.phones(), "post": bool(self.board.mail["code"] or self.board.mail["plan"]), "bins": bool(self.board.waste["address"] or self.board.waste["plans"] or self._waste_calendars())}

    async def _save_house(self, b: dict[str, Any], user_id: str | None) -> None:
        """Lagre det huset skal følge med på, og gi oppdraget til barna eller de voksne som er valgt."""
        name = clean(b.get("task"), 80)
        kids = [k for k in self.mgr.kids.values() if k.key in (b.get("kids") or [])]
        grown = [i for i in adults.grown(self.board.people) if i in (b.get("adults") or [])]
        only_shown = not kids and not grown and b.get("kind") in house.MACHINES and bool(b.get("entity"))  # maskinen vises på Styring, og ingen får oppdrag
        if not only_shown and (not (kids or grown) or not name):
            raise EngineError("mangler_navn", "Velg hvem som skal få oppdraget, og hva det heter.")
        chosen, tasks = [k.key for k in kids], {k.key: k.engine.tasks for k in self.mgr.kids.values()}
        house.check(self.board.house, b.get("id"), name, chosen, tasks)
        rule = house.save(self.board.house, {**b, "adults": grown, "task": name, **({"ask": False} if only_shown else {})})
        await self._link(rule, name, chosen, user_id)
        await self.save()
        self._watch()
        await self._read_house()  # slik det står nå, så den første endringen blir lagt merke til

    async def _link(self, rule: dict[str, Any], name: str, chosen: list[str], user_id: str | None) -> None:
        from .api import parent_action
        kids = {k.key: k for k in self.mgr.kids.values()}
        new = {"name": name, "description": "", "category": "", "minutes": 10, "kr": 1 if start_amounts(self.mgr.tr.currency) else 5, "max_per_day": 3}
        made = {k: list(v) for k, v in (rule.get("made") or {}).items() if k in kids}
        for what, key, task in house.plan(rule, name, chosen, {k: v.engine.tasks for k, v in kids.items()}, new):
            if what == "delete":
                await parent_action(self.mgr, "task_delete", {"barn": key, "id_oppdrag": task["id"]}, user_id)
                continue
            before = set(kids[key].engine.tasks)
            await parent_action(self.mgr, "task_save", {"barn": key, "task": task}, user_id)
            made[key] = made.get(key, []) + [t for t in kids[key].engine.tasks if t not in before]
        rule["made"] = {k: v for k, v in made.items() if v}

    async def _drop_house(self, ident: str, user_id: str | None) -> None:
        """Oppdrag som fantes fra før, blir vanlige igjen. De regelen laget, slettes."""
        if rule := next((r for r in self.board.house if r["id"] == ident), None):
            await self._link(rule, "", [], user_id)
            if rule.get("told"):
                await self.mgr.tell({"message": "clear_notification", "data": {"tag": f"fo_huset_{ident}"}})
        self.board.house = [r for r in self.board.house if r["id"] != ident]
        await self.save()
        self._watch()

    async def _set_house(self, ident: str, ready: bool) -> None:
        before = {r["id"] for r in self.board.house if r.get("ready")}
        for r in self.board.house:
            if r["id"] == ident:
                r.update(ready=dt_util.now().isoformat() if ready else None, asked=None, done=None)
        await self._house_changed(before, True)

    async def answer(self, ident: str, yes: bool) -> None:
        """«Legg ut» eller «Ikke nå», trykket i varselet. Har noen svart før, eller er maskinen startet på nytt, skjer det ingenting."""
        if any(r["id"] == ident and r.get("asked") for r in self.board.house):
            await self._set_house(ident, yes)
        else:
            await self.mgr.tell({"message": "clear_notification", "data": {"tag": f"fo_huset_{ident}"}})

    async def _try_house(self, ident: str) -> None:
        """«Prøv»: akkurat det som skjer når maskinen er ferdig."""
        before = {r["id"] for r in self.board.house if r.get("ready")}
        for r in self.board.house:
            if r["id"] == ident:
                house.signal(r, dt_util.now().isoformat())
        await self._house_changed(before, True)

    async def chore_ready(self, name: str, ready: bool) -> None:
        """Fra en automasjon, en knapp eller en NFC-brikke i Home Assistant."""
        rule = next((r for r in self.board.house if name.strip().casefold() in (r["name"].casefold(), r["id"])), None)
        if rule is None:
            raise EngineError("ukjent", f"Fant ikke {name} under Huset følger med.")
        await self._set_house(rule["id"], ready)

    # ---------- bilder av oppdrag, når en voksen har slått det på ----------
    def _proof_name(self, sid: str) -> str:
        return hashlib.sha256(sid.encode()).hexdigest()[:32]

    async def keep_proof(self, sid: str, photo: Any) -> None:
        m = re.fullmatch(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", str(photo)[: pictures.MAX_UPLOAD * 2])
        try:
            raw = base64.b64decode(m.group(1), validate=True) if m else b""
        except binascii.Error:
            raw = b""
        small = await self.hass.async_add_executor_job(pictures.shrink, raw, "rett") if raw and len(raw) <= pictures.MAX_UPLOAD else None
        if not small:
            raise EngineError("ugyldig_bilde", "Klarte ikke å bruke bildet. Prøv et annet.")

        def write() -> None:
            os.makedirs(self.proofs, exist_ok=True)
            week = time.time() - 7 * 86_400
            for f in os.scandir(self.proofs):  # det ingen svarte på, skal ikke bli liggende
                if f.is_file() and f.stat().st_mtime < week:
                    os.remove(f.path)
            with open(os.path.join(self.proofs, self._proof_name(sid) + ".jpg"), "wb") as f:
                f.write(small)
        await self.hass.async_add_executor_job(write)

    async def drop_proof(self, sid: str) -> None:
        self._signed.pop(sid, None)

        def remove() -> None:
            try:
                os.remove(os.path.join(self.proofs, self._proof_name(sid) + ".jpg"))
            except FileNotFoundError:
                pass
        await self.hass.async_add_executor_job(remove)

    def proof_url(self, sid: str) -> str:
        """Adressen virker i en uke, og bare for dette ene bildet. Den går bare til foreldrene."""
        until, url = self._signed.get(sid, (0.0, ""))
        if until < time.monotonic():
            url = async_sign_path(self.hass, f"/api/familie_oppdrag/bevis/{self._proof_name(sid)}.jpg", timedelta(days=7), use_content_user=True)
            self._signed[sid] = (time.monotonic() + 5 * 86_400, url)
        return url

    async def proof(self, name: str) -> bytes | None:
        def read() -> bytes | None:
            try:
                with open(os.path.join(self.proofs, name + ".jpg"), "rb") as f:
                    return f.read()
            except FileNotFoundError:
                return None
        return await self.hass.async_add_executor_job(read) if re.fullmatch(r"[0-9a-f]{32}", name) else None

    async def _signal(self, phase: str, e: dict[str, Any], test: bool = False) -> None:
        """Si fra i huset: en hendelse til egne automasjoner, og lys og høyttaler hvis familien har valgt det."""
        t, drive = e["trip"], self.board.drive
        missing = [b["text"] for b in t["bring"] if not b["done"]]
        self.hass.bus.async_fire(f"{DOMAIN}_ut_dora", {"phase": phase, "title": e["title"], "people": [p["name"] for p in self.board.people if p["id"] in e["people"]], "start": e["start"], "leave": t["leave"], "driver": t.get("name"), "bring": missing, "test": test})
        if not test and drive["phone"] in (phase, "begge") and phase != "fem":
            await self._tell_leaving(phase, e, missing)
        if phase == "snart":
            return
        if drive["light"]:
            self._background("lys", self._blink(drive["light"]))
        voice = next(iter(sorted(self.hass.states.async_entity_ids("tts"))), None)
        if drive["speaker"] and voice:
            words = [f"{trips.headline(e['title'], self._names(e['people']))}.", "Nå må dere gå." if phase == "naa" else "Dere må gå om fem minutter."]
            if missing:
                words.append("Husk " + (missing[0] if len(missing) == 1 else ", ".join(missing[:-1]) + " og " + missing[-1]) + ".")
            text = " ".join(self.mgr.tr(w) for w in words)
            self._background("tale", self._quietly("tts", "speak", {"entity_id": voice, "media_player_entity_id": drive["speaker"], "message": text}))

    async def _tell_leaving(self, phase: str, e: dict[str, Any], missing: list[str]) -> None:
        """På telefonen til dem turen gjelder, og den som kjører. Har ingen av dem telefon, får foreldrene det."""
        t, key = e["trip"], trips.token(trips.occasion(e))
        who = [p for p in self.board.people if (p["id"] in e["people"] and stay.here(p, dt_util.now().date())) or p["id"] == t["who"]]
        own = [p for p in who if (key, p["id"]) in self._located]  # de har fått sin egen tid, fra der de er
        if own and len(own) == len(who):
            return
        phones = list(dict.fromkeys(n for p in who if p not in own for n in self._phones_of(p))) or self.mgr.parent_phones()
        minutes = max(0, round((datetime.fromisoformat(t["leave"]) - dt_util.now()).total_seconds() / 60))
        text = [f"{trips.headline(e['title'], self._names(e['people']))} kl. {e['start'][11:16]}."]
        if missing:
            text.append(f"Husk: {', '.join(missing)}.")
        if t["who"] and t["who"] not in ("self", "none"):
            text.append(f"{t['name']} kjører.")
        data = {"title": "Nå må dere gå!" if phase == "naa" or not minutes else f"Dere må gå om {minutes} min", "message": " ".join(self.mgr.tr(x) for x in text),
                "data": {"tag": f"fo_gaa_{key}", "group": "familie_oppdrag", "url": "/familietavla", "clickAction": "/familietavla", "push": {"interruption-level": "time-sensitive"},
                         }}
        self._told_leaving[key] = (e, phones)
        for phone in phones:
            await self.mgr.tell_phones([phone], {**data, "data": {**data["data"], "actions": [{"action": f"FO_GATT_{key}", "title": "Vi har gått"}, *self._way(phone, e, t.get("mode") or self.board.drive["mode"])]}})

    async def left(self, key: str) -> None:
        """«Vi har gått», trykket i varselet."""
        e, phones = self._told_leaving.pop(key, (None, []))
        if e is None:
            e = next((x for x in await self._agenda(dt_util.now().date()) if trips.token(trips.occasion(x)) == key), None)
        if e is None:
            return
        async with self._lock:
            self.board.tick(str(e["start"])[:10], key, True)
            await self.save()
        data = {"message": "clear_notification", "data": {"tag": f"fo_gaa_{key}"}}
        await (self.mgr.tell_phones(phones, data) if phones else self.mgr.tell(data))

    async def _quietly(self, domain: str, service: str, data: dict[str, Any]) -> None:
        try:
            await self.hass.services.async_call(domain, service, data, blocking=True)
        except Exception as err:  # noqa: BLE001 - et lys eller en høyttaler som ikke svarer, skal ikke stoppe tavla
            _LOGGER.warning("%s.%s virket ikke: %s", domain, service, err)

    async def _blink(self, light: str) -> None:
        """Tre blink, og så tilbake slik det var."""
        state = self.hass.states.get(light)
        if state is None or state.state not in ("on", "off"):
            return
        was_on = state.state == "on"
        keep: dict[str, Any] = {}
        if was_on:
            a = state.attributes
            keep = {"brightness": a["brightness"]} if a.get("brightness") is not None else {}
            if a.get("color_mode") == "color_temp" and a.get("color_temp_kelvin"):
                keep["color_temp_kelvin"] = a["color_temp_kelvin"]
            elif a.get("color_mode") in ("hs", "xy", "rgb", "rgbw", "rgbww") and a.get("hs_color"):
                keep["hs_color"] = list(a["hs_color"])
        try:
            for _ in range(3):
                await self._quietly("light", "turn_off" if was_on else "turn_on", {"entity_id": light})
                await asyncio.sleep(.8)
                await self._quietly("light", "turn_on" if was_on else "turn_off", {"entity_id": light, **(keep if was_on else {})})
                await asyncio.sleep(.8)
        finally:
            if was_on:
                await self._quietly("light", "turn_on", {"entity_id": light, **keep})

    # ---------- varsel kvelden før tømming ----------
    async def tick(self) -> None:
        now = dt_util.now()
        await self._tick_house(now)
        await self._tick_trips(now)
        self._tick_mealie()
        await self._tick_cook(now)
        if self._swept != now.date():  # planer som er gått ut, ryddes én gang om dagen
            self._swept = now.date()
            self.board.tidy_plans(self._swept)
            await self.hass.async_add_executor_job(self._sweep_plans)
        if self.board.schools and time.monotonic() >= self._school_next:
            if self._school_next == 0.0:  # vent litt etter oppstart
                self._school_next = time.monotonic() + 600
            else:
                self._school_next = time.monotonic() + 7 * 86_400
                await self._school_check()
        if self.board.remind_due(now) and await self._remind(now):
            self.board.remind["sent"] = now.date().isoformat()
            await self.save()

    # ---------- den som lager mat ----------
    def _phone_list(self) -> list[dict[str, str]]:
        """Telefonene med Home Assistant-appen."""
        return [{"id": n, "name": n.removeprefix("mobile_app_").replace("_", " ").capitalize()} for n in sorted(self.hass.services.async_services_for_domain("notify")) if n.startswith("mobile_app_")]

    def _share_phones(self) -> None:
        """Telefonen som er valgt til et barn på tavla, gjelder også for varslene om skjermtid."""
        self.mgr.chosen_phones = {p["kid"]: p["phone"] for p in self.board.people if p.get("kid") and p.get("phone")}

    def _phones_of(self, person: dict[str, Any] | None) -> list[str]:
        """Telefonen til én person: den som er valgt, barnets egen, eller den som hører til samme bruker i Home Assistant."""
        if person is None:
            return []
        if person.get("phone") and self.hass.services.has_service("notify", person["phone"]):
            return [person["phone"]]
        if kid := self.mgr.kids.get(person.get("kid") or ""):
            return self.mgr.child_phones(kid)
        state = self.hass.states.get(person["tracker"]) if person.get("tracker") else next((s for s in self.hass.states.async_all("person") if s.name.casefold() == person["name"].casefold()), None)
        user = state.attributes.get("user_id") if state else None
        names = [f"mobile_app_{slugify(e.data.get('device_name') or e.title)}" for e in self.hass.config_entries.async_entries("mobile_app") if user and e.data.get("user_id") == user]
        return [n for n in names if self.hass.services.has_service("notify", n)]

    async def _tick_cook(self, now: datetime) -> None:
        day = now.date().isoformat()
        dinner = self.board.planned().get(day)
        minutes = self.board.dish_minutes(dinner["dish"]) if dinner else None
        eat = self.board.dinner_time(day, self.usual_dinner())
        if key := cook.due(self.board.cook, now, dinner, eat, minutes):
            await self._tell_cook(now, dinner, eat, minutes)
            self.board.cook.update(sent=key, again=None)
            await self.save()

    async def _tell_cook(self, now: datetime, dinner: dict[str, Any], eat: str, minutes: int) -> int:
        start, _ = cook.times(now, eat, minutes)
        person = next((p for p in self.board.people if p["name"] == dinner.get("cook")), None)
        late = now >= start
        data = {"title": "Tid for å lage middag" if late else f"Start middagen kl. {start:%H:%M}",
                "message": f"{dinner['name']} skal være ferdig kl. {eat}. Det tar omtrent {minutes} min.",
                "data": {"tag": "fo_kokk", "group": "familie_oppdrag", "url": "/familietavla", "clickAction": "/familietavla", "push": {"interruption-level": "time-sensitive"},
                         "actions": [{"action": "FO_KOKK_10", "title": "Minn meg om 10 min"}]}}
        if phones := self._phones_of(person):
            await self.mgr.tell_phones(phones, data)
            return len(phones)
        await self.mgr.tell(data)  # vet ikke hvem som lager, eller hvilken telefon det er
        return self.mgr.phones()

    async def cook_later(self) -> None:
        """«Minn meg om 10 min», trykket i varselet."""
        if self.board.cook["sent"]:
            self.board.cook["again"] = (dt_util.now() + timedelta(minutes=10)).isoformat()
            await self.save()

    async def _try_cook(self) -> None:
        now = dt_util.now()
        dinner = self.board.planned().get(now.date().isoformat()) or {"name": self.mgr.tr("Middagen"), "dish": None, "cook": None}
        if not await self._tell_cook(now, dinner, self.board.dinner_time(now.date().isoformat(), self.usual_dinner()), self.board.dish_minutes(dinner["dish"]) or 45):
            raise EngineError("ingen_telefon", "Ingen telefoner er valgt for varsler. Velg dem i Home Assistant: Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Voksne, tilgang og varsler.")

    async def _remind(self, now: datetime, test: bool = False) -> bool:
        day = now.date() + timedelta(days=1)
        items = await self._waste(day, 1) or ([{"name": "Restavfall"}] if test else [])
        if items:
            names = [x["name"][:1].lower() + x["name"][1:] for x in items]
            text = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " og " + names[-1]
            await self.mgr.tell({"title": f"{text[:1].upper() + text[1:]} hentes i morgen", "message": "Sett ut dunkene i kveld." if len(items) > 1 else "Sett ut dunken i kveld.",
                                 "data": {"tag": "fo_avfall", "url": "/familietavla", "clickAction": "/familietavla"}})
        return True

    # ---------- bilder når ingen bruker tavla ----------
    async def _pictures(self) -> dict[str, str]:
        return await self._cached("bilder", 60, lambda: self.hass.async_add_executor_job(self._find_pictures))

    def _find_pictures(self) -> dict[str, str]:
        found = pictures.files(self.album)
        if time.monotonic() >= self._tidy_next:
            self._tidy_next = time.monotonic() + 600
            pictures.tidy(self.thumbs, found)
        return found

    async def picture(self, ident: str, size: str) -> bytes | None:
        path = (await self._pictures()).get(ident)
        return await self.hass.async_add_executor_job(pictures.read, path, size, self.thumbs) if path else None

    async def picture_list(self) -> list[str]:
        return list(await self._pictures())

    # ---------- det bare foreldre kan gjøre (etter PIN) ----------
    async def parent_act(self, name: str, b: dict[str, Any], user_id: str | None) -> Any:
        from .api import parent_action
        board = self.board
        if name == "state":
            return None
        if name == "styring":
            return await self.control_act(b, adult=True)
        if name == "sentral":
            return await self.central_act(b, adult=True)
        if name == "central/find":
            return self.central_find()
        if name == "central":
            async with self._lock:
                known = {s.entity_id for s in self.hass.states.async_all()}
                board.central = central.settings(board.central, b, [a["id"] for a in self._areas()], known)
                await self.save()
            return None
        if name == "skjerm/ny":  # api.py slipper bare inn administratorer hit
            return self.pairing.approve(self.board.tablets, b.get("kode"), b.get("navn"), dt_util.now().date().isoformat())["name"]
        if name == "skjerm/slett":
            async with self._lock:
                board.tablets = [t for t in board.tablets if t["id"] != b.get("id")]
                await self.save()
            return None
        if name == "adult/settings":
            async with self._lock:
                board.adult = adults.settings(board.adult, b, board.people)
                await self.save()
            return None
        if name == "control":
            async with self._lock:
                board.control = rooms.settings(board.control, b, [a["id"] for a in self._areas()], [s["id"] for s in self._things(("switch",))], self._dashboards())
                await self.save()
            return None
        if name == "shop/empty":  # krever PIN, også når det gjøres fra handlelista
            async with self._lock:
                now = await self._shopping()
                if self.options.get(CONF_SHOPPING) in self.problems:
                    raise EngineError("ingen_liste", "Får ikke hentet handlelista. Prøv igjen om litt.")
                await self._shop_remove([x["id"] for x in now])
                board.shop_tidy([])
                await self.save()
                return len(now)
        if name == "decide":
            yes, ident = bool(b.get("yes")), str(b.get("id"))
            if b.get("kind") == "oppdrag":
                return await parent_action(self.mgr, "approve" if yes else "reject", {"sid": ident, "reason": str(b.get("reason") or "")[:100]}, user_id) and None
            if b.get("kind") == "bok":
                return await parent_action(self.mgr, "book_decide", {"bid": ident, "approve": yes, "override": True}, user_id) and None
            return await parent_action(self.mgr, "carry_decide", {"rid": ident, "approve": yes}, user_id) and None
        if name in ("bonus", "payout", "task", "task/delete"):
            action, data = {"bonus": ("bonus", {"minutes": b.get("minutes")}), "payout": ("payout", {}), "task": ("task_save", {"task": b.get("task")}),
                            "task/delete": ("task_delete", {"id_oppdrag": b.get("id")})}[name]
            await parent_action(self.mgr, action, {**data, "barn": b.get("kid")}, user_id)
            return None
        if name == "house":
            return await self._save_house(b, user_id)
        if name == "house/delete":
            return await self._drop_house(str(b.get("id")), user_id)
        if name == "cook/try":
            return await self._try_cook()
        if name == "house/try":
            return await self._try_house(str(b.get("id")))
        if name in ("house/ready", "house/skip"):
            return await self._set_house(str(b.get("id")), name == "house/ready")
        if name == "free/fetch":
            return await self._fetch_school(b.get("place") or b.get("kommune"), b.get("kind") == "fylke")
        if name == "free/regions":
            return school.read_regions(await self._get(school.regions(self.hass.config.country), transport.HEADERS[transport.TRANSITOUS], "openholidaysapi.org"))
        if name == "free/open":
            return await self._fetch_open(b.get("place"))
        if name == "free/check":
            await self._school_check()
            return sum(bool(s["offer"]) for s in board.schools)
        if name == "calendars":
            return self._choose_calendars(b)
        if name == "calendar/new":
            return await self._new_calendar(clean(b.get("name"), 40))
        if name == "stop/search":
            return await self._stop_search(b.get("text"))
        if name == "stop/routes":
            return await self._stop_routes(b.get("stop"))
        if name in ("mail/code", "mail/plan", "mail/off"):
            return await self._set_mail(name, b)
        if name == "waste/search":
            return await self._waste_search(b.get("text"))
        if name in ("picture", "picture/delete"):
            await self.hass.async_add_executor_job(*((pictures.save, self.album, b.get("data")) if name == "picture" else (pictures.remove, self.album, str(b.get("id")))))
            self._cache.pop("bilder", None)
            if name == "picture/delete":  # det krympede bildet skal også bort med en gang
                self._tidy_next = 0.0
                await self._pictures()
            return None
        if name == "plan":
            return await self._save_plan(b)
        if name == "plan/delete":
            async with self._lock:
                board.delete_plan(b.get("id"))
                await self.save()
            await self.hass.async_add_executor_job(self._sweep_plans)
            return None
        if name == "drive/locate":
            return await self._locate_test()
        if name == "drive/test":
            return await self._signal("naa", {"title": self.mgr.tr("Dette er en prøve"), "start": dt_util.now().isoformat(), "people": [], "trip": {"leave": dt_util.now().isoformat(), "bring": [], "name": None}}, test=True)
        if name == "remind/test":
            if not self.mgr.phones():
                raise EngineError("ingen_telefon", "Ingen telefoner er valgt for varsler. Velg dem i Home Assistant: Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Voksne, tilgang og varsler.")
            return await self._remind(dt_util.now(), test=True)
        result = None
        async with self._lock:
            if name == "person/phone":
                person = next((p for p in board.people if p["id"] == b.get("id")), None)
                if person is None:
                    raise EngineError("ukjent_person", "Ukjent person.")
                person["phone"] = b["phone"] if any(x["id"] == b.get("phone") for x in self._phone_list()) else None
                self._share_phones()
            elif name in ("stay", "stay/swap", "stay/swap/delete"):
                board.set_stay(name, b, dt_util.now().date())
                self._set_ready()
            elif name == "person":
                await self._save_person(b)
            elif name == "person/delete":
                person = next((p for p in board.people if p["id"] == b.get("id")), None)
                if person and person.get("kid"):
                    raise EngineError("er_barn", "Barn med oppdrag fjernes i innstillingene til Familie-oppdrag.")
                board.delete_person(b.get("id"))
                if person:
                    await self.hass.async_add_executor_job(self._write_photo, person["id"], None)
                    await self.hass.async_add_executor_job(self._sweep_plans)
            elif name == "free":
                board.add_free(b.get("name"), b.get("first"), b.get("last"), b.get("people"))
            elif name == "free/delete":
                board.delete_free(b.get("id"))
            elif name == "free/import":
                items = [x for x in b.get("items") or [] if isinstance(x, dict)][:60]
                people = [str(i) for i in b.get("people") or []]
                result = sum(board.add_free(x.get("name"), x.get("first"), x.get("last"), people, "skolerute") is not None for x in items)
                board.remember_school(b.get("source"), people, b.get("all"))
            elif name == "free/offer":
                result = board.answer_school(b.get("id"), bool(b.get("yes")))
            elif name == "free/forget":
                board.forget_school(b.get("id"))
            elif name == "feed":
                board.set_feed(b)
            elif name == "guide":
                board.set_guide(b)
            elif name == "theme":
                board.set_theme(b.get("theme"))
            elif name == "countdown":
                result = board.add_countdown(b.get("name"), b.get("date"), dt_util.now().date())
            elif name == "countdown/auto":
                board.set_count(b.get("on"))
            elif name == "countdown/delete":
                board.delete_countdown(b.get("id"))
            elif name == "stop":
                board.save_stop(b, transport.source_for(self.hass.config.country))
            elif name == "stop/delete":
                gone = {f"{s['source']} {s['stop']}" for s in board.stops if s["id"] == b.get("id")}
                board.delete_stop(b.get("id"))
                for key in gone:
                    self._trips.pop(key, None)
                    self.problems.pop(key, None)
            elif name == "waste/address":
                before = board.waste["address"], board.waste["items"]
                board.waste["address"], board.waste["items"] = {"id": str(b.get("id"))[:40], "name": clean(b.get("name"))} if b.get("id") else None, []
                self.problems.pop("avfall", None)
                await self._waste_fetch()
                if "avfall" in self.problems:
                    board.waste["address"], board.waste["items"] = before
                    raise EngineError("ikke_kontakt", self.problems.pop("avfall"))
            elif name == "waste/plan":
                board.save_waste_plan(b)
            elif name == "waste/plan/delete":
                board.delete_waste_plan(b.get("id"))
            elif name == "waste/color":
                board.waste_color(b.get("kind"), b.get("color"))
            elif name == "message/delete":
                board.remove_message(b.get("id"))
            elif name == "remind":
                board.set_remind(b)
            elif name == "show":
                board.set_show(b)
            elif name == "drive":
                trips.set_settings(board, b)
            elif name == "marks":
                board.marks = bool(b.get("on"))
            elif name == "cook":
                lead = int(b.get("lead", board.cook["lead"]))
                board.cook.update(on=bool(b.get("on")), lead=lead if lead in cook.LEADS else 10)
            else:
                raise EngineError("ukjent_handling", "Ukjent handling.")
            await self.save()
        self._forget_events()
        return result

    # ---------- ukeplaner ----------
    async def _save_plan(self, b: dict[str, Any]) -> int:
        """Sidene er alt gjort om til bilder i nettleseren, så gamle nettbrett kan vise dem."""
        raw, people = b.get("pages"), [str(i) for i in b.get("people") or []]
        if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_PAGES:
            raise EngineError("for_mange_sider", f"En plan kan ha opptil {MAX_PAGES} sider.")
        if not people:
            raise EngineError("ukjent_person", "Velg hvem planen er til.")
        pages = [await self.hass.async_add_executor_job(pictures.page, x) for x in raw]
        async with self._lock:
            for person in people:
                plan = self.board.save_plan(person, b.get("week"), len(pages), dt_util.now().date(), b.get("month"))
                for n, page in enumerate(pages):
                    await self.hass.async_add_executor_job(self._write_photo, f"plan-{plan['id']}-{n}", page)
            await self.save()
        await self.hass.async_add_executor_job(self._sweep_plans)
        return len(people)

    def _sweep_plans(self) -> None:
        """Bildene av planer som er byttet ut, slettet eller gått ut."""
        known = {p["id"] for p in self.board.plans}
        if os.path.isdir(self.photos):
            for f in os.listdir(self.photos):
                if (m := re.fullmatch(r"plan-([0-9a-f]{12})-\d\.jpg(?:\.ny)?", f)) and m.group(1) not in known:
                    os.remove(os.path.join(self.photos, f))

    async def plan_page(self, path: str) -> bytes | None:
        ident, _, page = path.partition("/")
        if not any(p["id"] == ident and page in map(str, range(p["pages"])) for p in self.board.plans):
            return None
        return await self._read_photo(f"plan-{ident}-{page}")

    async def _save_person(self, b: dict[str, Any]) -> None:
        old = next((p for p in self.board.people if p["id"] == b.get("id")), None)
        photo = b.get("photo")
        raw = None
        if photo:
            m = re.fullmatch(r"data:image/png;base64,([A-Za-z0-9+/=]+)", str(photo)[: MAX_PHOTO * 2])
            try:
                raw = base64.b64decode(m.group(1), validate=True) if m else b""
            except binascii.Error:
                raw = b""
            if not raw.startswith(PNG) or len(raw) > MAX_PHOTO:
                raise EngineError("ugyldig_bilde", "Klarte ikke å bruke bildet. Prøv et annet.")
        person = self.board.save_person({**b, "name": old["name"] if old and old.get("kid") else b.get("name")})
        if raw:
            await self.hass.async_add_executor_job(self._write_photo, person["id"], raw)
            person["photo"] = f"{time.time_ns():x}"  # nytt nummer, så skjermene henter det nye bildet
        elif photo == "":
            await self.hass.async_add_executor_job(self._write_photo, person["id"], None)
            person.pop("photo", None)

    def _photo_path(self, name: str) -> str:
        return os.path.join(self.photos, f"{name}.{'jpg' if name.startswith(('rett-', 'plan-')) else 'png'}")

    def _write_photo(self, ident: str, raw: bytes | None) -> None:
        path = self._photo_path(ident)
        if raw is None:
            if os.path.exists(path):
                os.remove(path)
            return
        os.makedirs(self.photos, exist_ok=True)
        with open(path + ".ny", "wb") as f:
            f.write(raw)
        os.replace(path + ".ny", path)

    async def photo(self, ident: str) -> bytes | None:
        if not any(p["id"] == ident and p.get("photo") for p in self.board.people):  # bare kjente personer, aldri en fri filsti
            return None
        return await self._read_photo(ident)

    async def _read_photo(self, name: str) -> bytes | None:
        def read() -> bytes | None:
            try:
                with open(self._photo_path(name), "rb") as f:
                    return f.read()
            except FileNotFoundError:
                return None
        return await self.hass.async_add_executor_job(read)

    async def _fetch_school(self, kommune: Any, county: bool = False) -> list[dict[str, Any]]:
        name = school.slug(kommune or "")
        if not name:
            raise EngineError("mangler_kommune", "Velg fylke." if county else "Skriv hvilken kommune skolen ligger i.")
        try:
            async with async_get_clientsession(self.hass).get((school.SOURCE_COUNTY if county else school.SOURCE).format(name), timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status == 404:
                    raise EngineError("ukjent_kommune", "Fant ingen skolerute der. Sjekk skrivemåten, eller legg inn dagene selv.")
                r.raise_for_status()
                raw = b""
                async for part in r.content.iter_chunked(65536):  # read(n) kan gi bare den første biten
                    raw += part
                    if len(raw) > 1_000_000:
                        break
        except (aiohttp.ClientError, TimeoutError) as err:
            raise EngineError("ikke_kontakt", "Får ikke kontakt med skoleruta nå. Prøv igjen senere.") from err
        text = raw.decode("utf-8", "replace")
        if "END:VCALENDAR" not in text:
            raise EngineError("ikke_kontakt", "Fikk ikke hele skoleruta. Prøv igjen.")
        return school.free_periods(school.parse_ics(text), dt_util.now().date())
