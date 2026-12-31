"""Skjermene, og det som starter og stopper dem.

En skjerm med styring åpnes når et barn starter en godkjent økt, og stoppes når økten er over. Med vakt stoppes den også
når den brukes uten at noen har en økt. Bryteren «Voksen bruker …» slår av vakten og holder skjermen åpen.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CHILDREN, CONF_DEVICE, CONF_FREE, CONF_GUARD, CONF_KIND, CONF_NAME, CONF_OWN, CONF_REVERSE, CONF_STOP, CONF_WAKE,
    KIND_INTEGRATIONS, NINTENDO, PS4, PS5,
)

if TYPE_CHECKING:
    from .manager import Manager

_LOGGER = logging.getLogger(__name__)
NINTENDO_DOMAIN = "nintendo_parental_controls"
GUARD_DELAY = 20  # sekunder en skjerm får være på uten økt før vakten stopper den
RETRY_DELAY = 40  # sekunder til vi sjekker om den faktisk stoppet
MAX_TRIES = 3
ONE_WAY = ("button", "input_button", "script", "scene")  # kan bare stoppe, og viser ikke om skjermen er på
MQTT_NAMES = {PS5: ("playstation 5", "ps5"), PS4: ("playstation 4", "ps4")}
GONE = ("unavailable", "unknown")
NOT_ON = {"off", "standby", "unavailable", "unknown"}


def device_entities(hass: HomeAssistant, kind: str, device_id: str) -> dict[str, str]:
    """Finn entitetene vi trenger på en enhet: hva som slår av, hva som viser om den er på, og grensen på Switch."""
    entries = [e for e in er.async_entries_for_device(er.async_get(hass), device_id) if not e.disabled_by]
    if platforms := KIND_INTEGRATIONS.get(kind):
        entries = [e for e in entries if e.platform in platforms]

    def first(domain: str, *hints: str) -> str | None:
        found = [e for e in entries if e.domain == domain]
        for hint in hints:
            for e in found:
                if hint in f"{e.unique_id} {e.translation_key or ''} {e.entity_id}".lower():
                    return e.entity_id
        return found[0].entity_id if len(found) == 1 else None

    if kind == NINTENDO:
        out = {"limit": first("number", "screentime"), "lock": first("switch", "suspend"), "used": first("sensor", "playing_time", "used_screen_time")}
    elif kind in (PS4, PS5) and any(e.platform == "mqtt" for e in entries):  # appen PS5 MQTT
        power = first("switch", "power")
        out = {"power": power, "status": power}
    else:
        player = first("media_player")
        out = {"power": player, "status": player}
    return {k: v for k, v in out.items() if v}


def device_complete(kind: str, found: dict[str, str]) -> bool:
    return {"limit", "lock", "used"} <= set(found) if kind == NINTENDO else "power" in found


async def restore(hass: HomeAssistant, old: dict[str, Any]) -> bool:
    """Sett grensen og låsen på en Switch tilbake. Usant når den ikke svarer, så det kan prøves igjen."""
    registry = er.async_get(hass)
    limit, lock = (registry.async_get_entity_id(d, NINTENDO_DOMAIN, u) if u else None for d, u in (("number", old["limit"]), ("switch", old["lock"])))
    if not limit and not lock:
        return True  # konsollen er ikke i Home Assistant lenger
    if any((s := hass.states.get(e)) is None or s.state in GONE for e in (limit, lock) if e):
        return False
    try:
        if limit:
            await hass.services.async_call("number", "set_value", {"entity_id": limit, "value": old["value"]}, blocking=True)
        if lock:
            await hass.services.async_call("switch", "turn_on" if old["suspend"] else "turn_off", {"entity_id": lock}, blocking=True)
    except Exception:  # noqa: BLE001 - Nintendo svarer ikke alltid
        _LOGGER.warning("Klarte ikke å sette tilbake grensen på Switch. Prøver igjen", exc_info=True)
        return False
    return True


class Screen:
    def __init__(self, mgr: Manager, key: str, subentry_id: str, options: dict[str, Any]):
        self.mgr = mgr
        self.hass = mgr.hass
        self.key = key
        self.subentry_id = subentry_id
        self.options = options
        self.name: str = options[CONF_NAME]
        self.kind: str = options[CONF_KIND]
        self.adult = False  # en voksen bruker skjermen nå
        self.failed = False  # siste forsøk på å stoppe den virket ikke
        self._tries = 0
        self._pending: CALLBACK_TYPE | None = None
        self._entities: dict[str, str] = {}
        self._waiting = False  # venter på at Switch skal svare

    # ---------- egenskaper ----------
    def used_by(self, kid_key: str) -> bool:
        chosen = self.options.get(CONF_CHILDREN) or []
        return not chosen or kid_key in chosen

    @property
    def free(self) -> bool:
        return self.options.get(CONF_FREE, True)

    @property
    def controlled(self) -> bool:
        """Integrasjonen stopper skjermen selv."""
        return not self.options.get(CONF_OWN) and bool(self.options.get(CONF_DEVICE) or self.options.get(CONF_STOP))

    @property
    def nintendo(self) -> bool:
        """En Switch vi låser og åpner selv."""
        return self.controlled and self.kind == NINTENDO and bool(self.options.get(CONF_DEVICE))

    @property
    def level(self) -> str:
        return "automatisk" if self.controlled or self.options.get(CONF_OWN) else "aeresord"

    @property
    def guarded(self) -> bool:
        return self.controlled and self.kind != NINTENDO and self.options.get(CONF_GUARD, False)

    def session(self) -> dict | None:
        """Økten som varer lengst, hos hvilket som helst av barna."""
        now = dt_util.utcnow()
        found = [a for k in self.mgr.kids.values() if (a := k.engine.summary(now)["active_session"]) and a["device"] == self.key]
        return max(found, key=lambda a: a["ends"]) if found else None

    def _watched(self) -> list[str]:
        """Entitetene som viser om skjermen er på."""
        if self.options.get(CONF_DEVICE):
            return [self._entities["status"]] if "status" in self._entities else []
        return [e for e in self.options.get(CONF_STOP) or [] if e.split(".")[0] not in ONE_WAY]

    def is_on(self) -> bool | None:
        """Er skjermen på nå? None når det ikke går an å vite."""
        states = [s.state for e in self._watched() if (s := self.hass.states.get(e))]
        if not states or all(s in ("unavailable", "unknown") for s in states):
            return None
        if self.options.get(CONF_REVERSE) and not self.options.get(CONF_DEVICE):
            return any(s == "off" for s in states)
        return any(s not in NOT_ON for s in states)

    # ---------- styring ----------
    def start(self) -> Callable[[], None]:
        """Følg med på skjermen. Returnerer en funksjon som slutter å følge med."""
        if not self.controlled:
            return lambda: None
        if device := self.options.get(CONF_DEVICE):
            self._entities = device_entities(self.hass, self.kind, device)
            if not device_complete(self.kind, self._entities):
                _LOGGER.warning("Fant ikke det som trengs for å styre %s. Åpne skjermen i innstillingene og velg enheten på nytt", self.name)
        unsub: list[Callable[[], None]] = []
        if watched := self._watched():
            @callback
            def _changed(event: Event[EventStateChangedData]) -> None:
                if self._tries and not self.is_on():  # den stoppet. Slås den på igjen, er det en ny sak
                    self._cancel()
                    self._tries, self.failed = 0, False
                    self.mgr.notify_listeners()
                    return
                self.check()

            unsub.append(async_track_state_change_event(self.hass, watched, _changed))

        def _stop() -> None:
            for fn in unsub:
                fn()
            self._cancel()
        return _stop

    @callback
    def _cancel(self) -> None:
        if self._pending:
            self._pending()
            self._pending = None

    @callback
    def check(self) -> None:
        """Vakten: er skjermen på uten at noen har lov, stoppes den om litt."""
        if not self.guarded or self._pending or self.adult or self.session() or not self.is_on():
            return
        self._later(GUARD_DELAY)

    @callback
    def _later(self, seconds: float) -> None:
        async def _run(now: datetime) -> None:
            self._pending = None
            if self.adult or self.session():
                self._tries = 0
                return
            if self._tries and not self.is_on():  # den stoppet
                self._tries, self.failed = 0, False
                self.mgr.notify_listeners()
                return
            if not self._tries and not self.is_on():
                return
            await self.close(retry=True)
        self._cancel()
        self._pending = async_call_later(self.hass, seconds, _run)

    async def sync(self) -> None:
        """Når Home Assistant har startet: en Switch er låst til noen har tid."""
        if self.nintendo:
            await (self.open() if self.session() or self.adult else self.close())
        self.check()

    async def open(self) -> None:
        """En økt har startet, eller en voksen skal bruke skjermen."""
        self._cancel()
        self._tries, self.failed = 0, False
        if not self.controlled:
            return
        if self.nintendo:
            await self._switch_open()
            return
        if self.options.get(CONF_WAKE):
            await self._switch(on=True)

    # ---------- Nintendo Switch ----------
    def _read(self, what: str) -> str | None:
        state = self.hass.states.get(self._entities.get(what, ""))
        return None if state is None or state.state in GONE else state.state

    async def _keep(self) -> bool:
        """Ta vare på grensen foreldrene hadde, før vi rører den første gang. Usant når den ikke kan leses, og da skrives ingenting."""
        device, registry = self.options.get(CONF_DEVICE), er.async_get(self.hass)
        await self.mgr.restore_removed()  # byttet til en annen konsoll: den gamle først
        if (old := self.mgr.before.get(self.key)) and old["device"] == device:
            return True
        if old:
            return False  # den forrige konsollen venter på å bli satt tilbake
        limit, lock = self._read("limit"), self._read("lock")
        ids = {k: e.unique_id for k in ("limit", "lock") if (e := registry.async_get(self._entities.get(k, "")))}
        try:
            value = float(limit or "")
        except ValueError:
            return False
        if lock not in ("on", "off") or len(ids) < 2:
            return False
        if self.key in self.mgr.unsure:  # tallene er våre egne fra en eldre versjon: tilbake til uten grense, slik en Switch er fra start
            value, lock = -1, "off"
        self.mgr.before[self.key] = {"device": device, **ids, "value": value, "suspend": lock == "on"}
        self.mgr.unsure.discard(self.key)
        await self.mgr.save_pin()
        return True

    async def _switch_open(self) -> None:
        """Åpne konsollen: like lenge som økten varer, eller uten grense for en voksen."""
        if not await self._keep():
            self._again()
            return
        session = self.session()
        if self.adult:
            value = -1
        elif session:
            left = (datetime.fromisoformat(session["ends"]) - dt_util.utcnow()).total_seconds() / 60
            try:
                spent = float(self._read("used") or "")
            except ValueError:  # uten brukt tid ville grensen blitt for lav, og konsollen låst seg for tidlig
                self._again()
                return
            value = min(360, math.ceil(spent + max(1, left)))
        else:
            return
        await self._call("number", "set_value", self._entities.get("limit"), value=value)
        await self._call("switch", "turn_off", self._entities.get("lock"))

    @callback
    def _again(self) -> None:
        """Switch svarer ikke nå. Prøv igjen om litt, med det som gjelder da."""
        if not self._waiting:
            _LOGGER.warning("%s svarer ikke ennå. Prøver igjen", self.name)
        self._waiting = True

        async def _run(now: datetime) -> None:
            self._pending = None
            await self.sync()
            if not self._pending:
                self._waiting = False
        self._cancel()
        self._pending = async_call_later(self.hass, RETRY_DELAY, _run)

    async def close(self, retry: bool = False) -> None:
        """Økten er over, eller vakten sier fra."""
        if not self.controlled or self.adult or self.session():
            return
        if self.nintendo:
            if not await self._keep():
                self._again()
                return
            # Grensen 0 og «Suspend software» på låser konsollen, også når barnet stopper før tiden er ute.
            await self._call("number", "set_value", self._entities.get("limit"), value=0)
            await self._call("switch", "turn_on", self._entities.get("lock"))
            return
        if not retry:
            self._tries = 0
        if self._tries >= MAX_TRIES:
            self._tries, self.failed = 0, True
            _LOGGER.warning("%s stoppet ikke etter %s forsøk", self.name, MAX_TRIES)
            await self.mgr.notify_failed(self)
            self.mgr.notify_listeners()
            return
        self._tries += 1
        await self._switch(on=False)
        if self.is_on():
            self._later(RETRY_DELAY)  # noen bruker litt tid på å slå seg av
        else:
            self._tries, self.failed = 0, False

    async def _switch(self, on: bool) -> None:
        if self.options.get(CONF_DEVICE):
            if power := self._entities.get("power"):
                await self._call(power.split(".")[0], "turn_on" if on else "turn_off", power)
            return
        starting = on
        if self.options.get(CONF_REVERSE):
            on = not on
        for entity in self.options.get(CONF_STOP) or []:
            domain = entity.split(".")[0]
            if domain in ONE_WAY:
                if starting:
                    continue
                await self._call(domain, "press" if "button" in domain else "turn_on", entity)
            else:
                await self._call(domain, "turn_on" if on else "turn_off", entity)

    async def _call(self, domain: str, service: str, entity: str | None, **data: Any) -> None:
        if not entity:
            return
        try:
            await self.hass.services.async_call(domain, service, {"entity_id": entity, **data}, blocking=True)
        except Exception:  # noqa: BLE001 - en skjerm som ikke svarer, skal aldri velte regnskapet
            _LOGGER.warning("Klarte ikke %s.%s på %s", domain, service, entity, exc_info=True)

    async def set_adult(self, on: bool) -> None:
        if self.adult == on:
            return
        self.adult = on
        if on:
            self._cancel()
            self._tries, self.failed = 0, False
            if self.nintendo:
                await self._switch_open()
        elif not self.session():
            await self.close()
        self.mgr.notify_listeners()


def suggested_device(hass: HomeAssistant, kind: str, taken: set[str]) -> str | None:
    """Er det bare én enhet av denne typen i huset, foreslår vi den."""
    registry = dr.async_get(hass)
    found = []
    for entry in [e for domain in KIND_INTEGRATIONS.get(kind, ()) for e in hass.config_entries.async_entries(domain)]:
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
            label = f"{device.model} {device.name}".lower()
            if device.id in taken or (entry.domain == "mqtt" and not any(x in label for x in MQTT_NAMES[kind])):
                continue
            if device_complete(kind, device_entities(hass, kind, device.id)):
                found.append(device.id)
    return found[0] if len(found) == 1 else None
