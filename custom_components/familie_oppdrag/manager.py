"""Kobler regelmotoren til Home Assistant: lagring, historikk, varsler og tilgang. Hvert barn har sin egen motor."""
from __future__ import annotations

import asyncio
import json
import logging
import os
import shutil
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_CORE_CONFIG_UPDATE
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_point_in_utc_time, async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from .const import (
    CONF_ADULTS, CONF_CHILD, CONF_CHILD_NOTIFY, CONF_DEVICE, CONF_LANGUAGE, CONF_NOTIFY, CONF_PARENTS, EVENT_NAME, FIRST_CHILD, HISTORY_DIR,
    NINTENDO, RULE_KEYS, STORAGE_KEY, STORAGE_VERSION, SUBENTRY_CHILD, SUBENTRY_SCREEN, VERSION, WARN_MINUTES,
)
from .control import Screen, restore
from .engine import Engine, EngineError, default_tasks
from .language import NORWEGIAN, Translator, available, pick, start_amounts
from .pin import PinGate

_LOGGER = logging.getLogger(__name__)
PANEL_PATH = "/familie-oppdrag"
CONFIG_EVENT_TYPES = {"task_config_changed", "task_deleted"}
HISTORY_TYPES = {
    "task_submitted", "task_approved", "task_rejected", "session_started", "session_ended", "carry_requested", "carry_approved",
    "carry_declined", "book_submitted", "book_approved", "book_declined", "payout_marked", "bonus_granted", "nullstilt",
}


def _services(raw: str | list[str] | None) -> list[str]:
    """Varseltjenestene. Før 0.6.0 var de tekst med komma mellom."""
    return [s.strip().replace("notify.", "") for s in (raw.split(",") if isinstance(raw, str) else raw or []) if s.strip()]


class Kid:
    """Ett barn: valgene, oppdragene og historikken."""

    def __init__(self, key: str, subentry_id: str, options: dict[str, Any], directory: str, screens: list[Screen]):
        self.screens = {s.key: s for s in screens if s.used_by(key)}
        self.key = key
        self.subentry_id = subentry_id
        self.options = options
        self.name: str = options[CONF_CHILD]
        self.path = os.path.join(directory, "historikk.jsonl" if key == FIRST_CHILD else f"historikk-{key}.jsonl")
        self.engine = Engine()
        self.tr = Translator()

    @property
    def slug(self) -> str:
        return slugify(self.name) or "barn"

    @property
    def screen_time(self) -> bool:
        return self.engine.settings["screen_time"]

    @property
    def devices(self) -> list[str]:
        return list(self.screens) if self.screen_time else []

    def load(self, stored: dict[str, Any], events: list[dict]) -> None:
        settings = dict(stored.get("settings") or {})
        settings.update({k: self.options[k] for k in RULE_KEYS if k in self.options})
        settings.update(
            devices=list(self.screens), free_devices=[k for k, s in self.screens.items() if s.free],
            device_names={k: s.name for k, s in self.screens.items()})
        self.engine = Engine(tasks=stored.get("tasks") or self.starters(), settings=settings, events=events, tz=dt_util.get_default_time_zone())

    def starters(self) -> dict[str, dict]:
        """Oppdragene et nytt barn begynner med, på familiens språk."""
        tasks = default_tasks()
        for t in tasks.values():
            t.update({k: self.tr(t[k]) for k in ("name", "description", "category")})
            if start_amounts(self.tr.currency):
                t["kr"] = 1
        return tasks

    def read_history(self) -> list[dict]:
        out: list[dict] = []
        try:
            with open(self.path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        _LOGGER.warning("Hopper over ødelagt linje %s i %s", n, os.path.basename(self.path))
        except FileNotFoundError:
            pass
        return out

    def append_history(self, events: list[dict]) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as f:
            for ev in events:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def device_info(self) -> dict[str, dict[str, str]]:
        """Ærlig status per skjerm: «automatisk» når huset stopper den, ellers «aeresord»."""
        return {k: {"name": self.screens[k].name, "level": self.screens[k].level} for k in self.devices}

    def waiting(self, now: datetime) -> int:
        rp = self.engine.replay(now)
        return sum(x["status"] == "venter" for part in ("subs", "carries", "books") for x in rp[part].values())

    def owns(self, now: datetime, part: str, ident: str) -> bool:
        return ident in self.engine.replay(now)[part]

    def history(self, limit: int = 60) -> list[dict]:
        return [e for e in reversed(self.engine.events) if e["type"] in HISTORY_TYPES][:limit]


class Manager:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        self.hass = hass
        self.options = dict(entry.options)
        self._store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._lock = asyncio.Lock()
        self.pin = PinGate()
        self.directory = hass.config.path(HISTORY_DIR)
        self.screens: dict[str, Screen] = {}
        for sub in entry.subentries.values():
            if sub.subentry_type == SUBENTRY_SCREEN:
                key = sub.unique_id or sub.subentry_id
                self.screens[key] = Screen(self, key, sub.subentry_id, dict(sub.data))
        self.chosen_phones: dict[str, str] = {}
        self.kids: dict[str, Kid] = {}
        for sub in entry.subentries.values():
            if sub.subentry_type == SUBENTRY_CHILD:
                key = sub.unique_id or sub.subentry_id
                self.kids[key] = Kid(key, sub.subentry_id, dict(sub.data), self.directory, list(self.screens.values()))
        self.before: dict[str, dict[str, Any]] = {}  # slik Switch-ene sto før vi rørte dem, for hver skjerm
        self.unsure: set[str] = set()  # Switch-er en eldre versjon alt hadde endret
        self._removed: dict[str, Any] = {}  # oppdragene til barn som er fjernet. Tas vare på, men brukes ikke
        self._listeners: list[Callable[[], None]] = []
        self.hooks: list[Callable[[Kid, dict], Any]] = []  # tavla vil vite hva som skjer med oppdragene
        self.proof: Callable[[str], str | None] = lambda sid: None  # adressen til bildet av et oppdrag
        self._end: Callable[[], None] | None = None  # neste økt som går ut
        self.tr = Translator()
        self.languages: dict[str, str] = {}
        self._warned: set[str] = set()  # økter som allerede har fått 10-minuttersvarsel

    # ---------- oppstart ----------
    async def async_load(self) -> None:
        self.languages = await self.hass.async_add_executor_job(available)
        config = self.hass.config
        self.tr = await self.hass.async_add_executor_job(
            Translator, pick(self.options.get(CONF_LANGUAGE, NORWEGIAN), config.language, self.languages), config.currency or "NOK", config.country or "")
        data = await self._store.async_load() or {}
        self.fresh = not data  # helt ny installasjon
        stored = data.get("kids")
        if stored is None:  # før 0.5.0 lå det ene barnet rett i filen
            stored = {FIRST_CHILD: {"tasks": data["tasks"], "settings": data.get("settings")}} if data.get("tasks") is not None else {}
            if stored:
                await self.hass.async_add_executor_job(self._keep_copy)
        self.pin = PinGate(data.get("pin"))
        for kid in self.kids.values():
            events = await self.hass.async_add_executor_job(kid.read_history)
            kid.tr = self.tr
            kid.load(stored.get(kid.key) or {}, events)
        self._removed = {k: v for k, v in stored.items() if k not in self.kids}
        self.before = dict(data.get("before") or {})
        self.unsure = set(data.get("unsure") or [])
        if "before" not in data and not self.fresh:
            # Før 0.8.5 ble ikke det som sto fra før, tatt vare på. Da er tallene på konsollen våre egne, og ikke noe å sette tilbake
            self.unsure = {k for k, s in self.screens.items() if s.nintendo}
        if "kids" not in data or "before" not in data:
            await self._save_store()

    def _keep_copy(self) -> None:
        """Kopi av regnskapet slik det var før flere barn. Lages bare én gang."""
        target = os.path.join(self.directory, "kopi-for-0.5.0")
        if os.path.exists(target):
            return
        os.makedirs(target)
        for src in (os.path.join(self.directory, "historikk.jsonl"), self._store.path):
            if os.path.exists(src):
                shutil.copy2(src, target)

    async def _save_store(self) -> None:
        await self._store.async_save({"pin": self.pin.record, "before": self.before, "unsure": sorted(self.unsure), "kids": {
            **self._removed, **{k: {"tasks": x.engine.tasks, "settings": x.engine.settings} for k, x in self.kids.items()}}})

    # ---------- hvilket barn ----------
    def kid(self, ref: str | None = None) -> Kid:
        """Barnet med denne nøkkelen eller dette navnet. Uten valg: det første."""
        if not self.kids:
            raise EngineError("ingen_barn", "Legg til et barn i innstillingene til Familie-oppdrag først.")
        if not ref:
            return next(iter(self.kids.values()))
        if ref in self.kids:
            return self.kids[ref]
        for kid in self.kids.values():
            if ref.casefold() in (kid.name.casefold(), kid.slug):
                return kid
        raise EngineError("ukjent_barn", "Fant ikke dette barnet.")

    def kid_for(self, ref: str | None) -> Kid:
        """Som kid(), men krever et valg når det finnes flere barn."""
        if not ref and len(self.kids) > 1:
            raise EngineError("velg_barn", "Velg hvilket barn det gjelder.")
        return self.kid(ref)

    def owner(self, part: str, ident: str) -> Kid:
        """Barnet som har meldt oppdraget, boka eller sparingen."""
        now = dt_util.utcnow()
        return next((k for k in self.kids.values() if k.owns(now, part, ident)), None) or self.kid()

    # ---------- tilgang ----------
    def locale(self) -> dict[str, str]:
        """Det sidene trenger for å velge språk, klokke og valuta."""
        return {"lang": self.tr.lang, "country": self.hass.config.country or "", "currency": self.hass.config.currency or "NOK", "version": VERSION}

    def _speak(self, data: dict) -> dict:
        """Varselet på familiens språk."""
        extra = dict(data.get("data") or {})
        if extra.get("actions"):
            extra["actions"] = [{k: self.tr(v) if k in ("title", "textInputButtonTitle", "textInputPlaceholder") else v for k, v in a.items()} for a in extra["actions"]]
        return {**{k: self.tr(v) if k in ("title", "message") and v != "clear_notification" else v for k, v in data.items()}, "data": extra}

    def adults(self, word: str) -> str:
        """Hvem barnet spør, for eksempel «Mamma eller Pappa». Uten navn: «en voksen»."""
        names = [n.strip() for n in (self.options.get(CONF_ADULTS) or "").split(",") if n.strip()]
        if not names:
            return "en voksen"
        return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} {word} {names[-1]}"

    async def is_parent(self, user_id: str | None) -> bool:
        """Foreldre = valgte HA-brukere. Er ingen valgt, regnes administratorer som foreldre."""
        if user_id is None:
            return False
        user = await self.hass.auth.async_get_user(user_id)
        if user is None or not user.is_active:
            return False
        chosen = self.options.get(CONF_PARENTS) or []
        return user_id in chosen if chosen else user.is_admin

    async def user_name(self, user_id: str | None) -> str:
        if user_id:
            user = await self.hass.auth.async_get_user(user_id)
            if user:
                return user.name or "forelder"
        return "forelder"

    # ---------- handlinger ----------
    def add_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        """Entiteter melder seg her og oppdateres etter hver handling og hvert tikk."""
        self._listeners.append(cb)

        def _remove() -> None:
            if cb in self._listeners:
                self._listeners.remove(cb)
        return _remove

    def notify_listeners(self) -> None:
        for cb in list(self._listeners):
            try:
                cb()
            except Exception:  # noqa: BLE001 - en feil i en entitet skal aldri velte regnskapet
                _LOGGER.warning("Feil i entitetsoppdatering", exc_info=True)

    async def act(self, kid: Kid, fn: Callable[[Engine, datetime], Any]) -> Any:
        """Kjør én regelmotor-handling atomisk, lagre nye hendelser og send varsler."""
        async with self._lock:
            playing = kid.engine.summary(dt_util.utcnow())["active_session"]
            before = len(kid.engine.events)
            result = fn(kid.engine, dt_util.utcnow())
            new = kid.engine.events[before:]
            if new:
                await self.hass.async_add_executor_job(kid.append_history, new)
                if any(e["type"] in CONFIG_EVENT_TYPES for e in new):
                    await self._save_store()
        for ev in new:
            self._fire(kid, ev)
            for hook in self.hooks:
                await hook(kid, ev)
            await self._after_event(kid, ev)
            await self._steer(kid, ev, playing)
        if any(e["type"] in ("session_started", "session_ended", "nullstilt") for e in new):
            self._schedule_end()
        self.notify_listeners()
        return result

    async def _steer(self, kid: Kid, ev: dict, playing: dict | None) -> None:
        """Start eller stopp skjermen når en økt begynner eller slutter."""
        if ev["type"] == "session_started" and (screen := self.screens.get(ev["device"])):
            await screen.open()
        elif ev["type"] == "session_ended":
            started = next((e for e in reversed(kid.engine.events) if e["type"] == "session_started" and e["session_id"] == ev["session_id"]), None)
            screen = self.screens.get(started["device"]) if started else None
            old = (dt_util.utcnow() - datetime.fromisoformat(ev["ts"])).total_seconds() > 600
            if screen and not (old and screen.kind != NINTENDO):  # gikk ut mens Home Assistant var av: noen andre kan bruke den nå
                await screen.close()
        elif ev["type"] == "nullstilt" and playing and (screen := self.screens.get(playing["device"])):
            await screen.close()

    def _fire(self, kid: Kid, ev: dict) -> None:
        self.hass.bus.async_fire(EVENT_NAME, {"event": ev, "child": kid.name, "child_id": kid.key})

    async def tick(self) -> None:
        """Avslutt økter som er gått ut, og varsle om dem som snart gjør det."""
        for kid in list(self.kids.values()):
            await self.act(kid, lambda e, n: e.tick(n))
            await self._check_warning(kid)
        await self.restore_removed()
        for screen in self.screens.values():
            screen.check()

    async def restore_removed(self) -> None:
        """Skjermer som er fjernet, byttet ut eller styres av noen andre, får tilbake grensen foreldrene hadde."""
        for key, old in list(self.before.items()):
            screen = self.screens.get(key)
            if screen and screen.nintendo and screen.options.get(CONF_DEVICE) == old["device"]:
                continue
            if await restore(self.hass, old):
                self.before.pop(key, None)
                await self.save_pin()

    # ---------- skjermene ----------
    def start_screens(self) -> Callable[[], None]:
        stops = [s.start() for s in self.screens.values()]

        async def _started(hass: HomeAssistant) -> None:
            await self.restore_removed()
            for screen in self.screens.values():
                await screen.sync()

        async def _night(now: datetime) -> None:
            for screen in self.screens.values():  # «Voksen bruker» skal ikke bli stående på
                if screen.adult and not screen.is_on():
                    await screen.set_adult(False)
        @callback
        def _zone(event: Event) -> None:  # tidssonen kan byttes mens Home Assistant kjører
            for kid in self.kids.values():
                kid.engine.tz = dt_util.get_default_time_zone()
        stops.append(self.hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, _zone))
        stops.append(async_at_started(self.hass, _started))
        stops.append(async_track_time_change(self.hass, _night, hour=4, minute=0, second=0))
        self._schedule_end()

        def _stop() -> None:
            for fn in stops:
                fn()
            if self._end:
                self._end()
                self._end = None
        return _stop

    def _schedule_end(self) -> None:
        """Avslutt neste økt på sekundet, i stedet for å vente på neste tikk."""
        if self._end:
            self._end()
            self._end = None
        now = dt_util.utcnow()
        ends = [a["ends"] for k in self.kids.values() if (a := k.engine.summary(now)["active_session"])]
        if not ends:
            return

        async def _due(now: datetime) -> None:
            self._end = None
            await self.tick()
            self._schedule_end()
        self._end = async_track_point_in_utc_time(self.hass, _due, datetime.fromisoformat(min(ends)) + timedelta(seconds=1))

    async def notify_failed(self, screen: Screen) -> None:
        await self._notify({"title": f"{screen.name} stoppet ikke", "message": "Tiden er ute, men skjermen er fortsatt på. Se etter selv.",
                            "data": {"tag": f"fo_skjerm_{screen.key}", "group": "familie_oppdrag"}})

    async def save_pin(self) -> None:
        async with self._lock:
            await self._save_store()

    # ---------- varsler til foreldre ----------
    async def _notify(self, data: dict, phones: list[str] | None = None) -> None:
        if data.get("message") != "clear_notification":
            # Trykk på varselet åpner foreldrepanelet «Oppdrag» (iOS bruker url, Android clickAction).
            d = data.setdefault("data", {})
            d.setdefault("url", PANEL_PATH)
            d.setdefault("clickAction", PANEL_PATH)
        data = self._speak(data)
        for svc in phones or _services(self.options.get(CONF_NOTIFY)):
            try:
                await self.hass.services.async_call("notify", svc, data, blocking=False)
            except Exception:  # noqa: BLE001 - varsling skal aldri velte regnskapet
                _LOGGER.warning("Klarte ikke å sende varsel via notify.%s", svc, exc_info=True)

    def phones(self) -> int:
        return len(_services(self.options.get(CONF_NOTIFY)))

    def parent_phones(self) -> list[str]:
        return list(_services(self.options.get(CONF_NOTIFY)))

    def child_phones(self, kid: Kid) -> list[str]:
        chosen = self.chosen_phones.get(kid.key)  # valgt på tavla
        return [chosen] if chosen and self.hass.services.has_service("notify", chosen) else list(_services(kid.options.get(CONF_CHILD_NOTIFY)))

    async def tell_phones(self, phones: list[str], data: dict) -> None:
        """Til bestemte telefoner, for eksempel den som lager mat."""
        await self._notify(data, phones)

    async def tell(self, data: dict) -> None:
        """Et varsel fra tavla til foreldrene."""
        await self._notify(data)

    # ---------- tidskritiske varsler til barnets telefon ----------
    async def _notify_child(self, kid: Kid, title: str, message: str) -> None:
        data = {"title": self.tr(title), "message": self.tr(message), "data": {
            "tag": "fo_barn_okt", "group": "familie_oppdrag_barn",
            "push": {"interruption-level": "time-sensitive"}}}   # iOS: kommer gjennom fokusmodus
        for svc in self.child_phones(kid):
            try:
                await self.hass.services.async_call("notify", svc, data, blocking=False)
            except Exception:  # noqa: BLE001 - varsling skal aldri velte regnskapet
                _LOGGER.warning("Klarte ikke å sende varsel til barnet via notify.%s", svc, exc_info=True)

    async def _clear_child(self, kid: Kid) -> None:
        for svc in self.child_phones(kid):
            try:
                await self.hass.services.async_call(
                    "notify", svc, {"message": "clear_notification", "data": {"tag": "fo_barn_okt"}}, blocking=False)
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Klarte ikke å fjerne barnevarsel via notify.%s", svc, exc_info=True)

    async def _check_warning(self, kid: Kid) -> None:
        """Kalles hvert 30. sekund: varsle når det er 10 min igjen av en lang nok økt.

        Sender alltid hendelsen `session_warning` på bussen (for automasjoner, f.eks. tale på en høyttaler),
        og varsler barnets telefon hvis den er satt opp.
        """
        s = kid.engine.summary(dt_util.utcnow())
        a = s.get("active_session")
        if not a or a["session_id"] in self._warned or a["minutes"] <= WARN_MINUTES:
            return
        left = (datetime.fromisoformat(a["ends"]) - dt_util.utcnow()).total_seconds()
        if left <= WARN_MINUTES * 60:
            self._warned.add(a["session_id"])
            mins = max(1, round(left / 60))
            self._fire(kid, {"type": "session_warning", "session_id": a["session_id"], "device": a.get("device"), "minutes_left": mins})
            await self._notify_child(kid, "Skjermtid: snart ferdig", f"Det er {mins} minutter igjen av økten din.")

    async def _after_event(self, kid: Kid, ev: dict) -> None:
        t = ev["type"]
        if t == "session_ended":
            age = (dt_util.utcnow() - datetime.fromisoformat(ev["ts"])).total_seconds()
            if ev.get("reason") == "utlopt" and age > 300:
                pass   # gammel økt som utløp mens HA var nede: ikke send utdatert varsel
            elif ev.get("reason") == "utlopt":
                left = kid.engine.summary(dt_util.utcnow())["remaining_minutes"]
                if left <= 0:
                    await self._notify_child(kid, "Skjermtiden er tom", "Du har ikke mer skjermtid i dag. Stopp og legg bort skjermen.")
                else:
                    await self._notify_child(kid, "Tiden er ute", "Økten din er ferdig. Stopp nå.")
            else:
                await self._clear_child(kid)   # stoppet selv: fjern gammelt varsel
        name = kid.name
        local = dt_util.as_local(datetime.fromisoformat(ev["ts"])).strftime("%H:%M")
        if t == "task_submitted":
            reward = f"+{ev['minutes']} min, +{ev['kr']} kr" if kid.screen_time else f"+{ev['kr']} kr"
            msg = f"Kl. {local}. Belønning: {reward}."
            if ev.get("message"):
                msg += f" {name} skriver: «{ev['message']}»"
            image = self.proof(ev["sid"]) if ev.get("photo") else None
            await self._notify({"title": f"{name} har meldt ferdig: {ev['task_name']}", "message": msg, "data": {
                **({"image": image} if image else {}), "tag": f"fo_{ev['sid']}", "group": "familie_oppdrag",
                "actions": [{"action": f"FO_OK_{ev['sid']}", "title": "Godkjenn"},
                            {"action": f"FO_NO_{ev['sid']}", "title": "Ikke ferdig", "destructive": True}]}})
        elif t == "carry_requested":
            await self._notify({"title": f"{name} ber om å overføre tid", "message": f"{ev['minutes']} min til i morgen.", "data": {
                "tag": f"fo_{ev['rid']}", "group": "familie_oppdrag",
                "actions": [{"action": f"FO_COK_{ev['rid']}", "title": "Godkjenn"},
                            {"action": f"FO_CNO_{ev['rid']}", "title": "Avslå", "destructive": True}]}})
        elif t == "book_submitted":
            extra = " Boka er registrert før." if ev.get("duplicate") else ""
            await self._notify({"title": f"{name} har lest en bok", "message": f"«{ev['title']}».{extra}", "data": {
                "tag": f"fo_{ev['bid']}", "group": "familie_oppdrag",
                "actions": [{"action": f"FO_BOK_{ev['bid']}", "title": "Godkjenn som ny lesing" if ev.get("duplicate") else "Godkjenn"},
                            {"action": f"FO_BNO_{ev['bid']}", "title": "Avslå", "destructive": True}]}})
        elif t == "bonus_granted":
            why = f" ({ev['reason']})" if ev.get("reason") else ""
            await self._notify_child(kid, "Bonustid!", f"Du fikk {ev['minutes']} minutter ekstra skjermtid{why}.")
        elif t in ("task_approved", "task_rejected"):
            await self._clear(f"fo_{ev['sid']}")
        elif t in ("carry_approved", "carry_declined"):
            await self._clear(f"fo_{ev['rid']}")
        elif t in ("book_approved", "book_declined"):
            await self._clear(f"fo_{ev['bid']}")

    async def _clear(self, tag: str) -> None:
        await self._notify({"message": "clear_notification", "data": {"tag": tag}})

    # ---------- visning ----------
    def snapshot(self, kid: Kid) -> dict:
        now = dt_util.utcnow()
        e = kid.engine
        rp = e.replay(now)
        return {
            **self.locale(), "child": kid.name, "child_id": kid.key, "now": now.isoformat(),
            "children": [{"id": k.key, "name": k.name} for k in self.kids.values()],
            "summary": e.summary(now), "tasks": e.task_list(now), "submissions": e.submissions(now)[:30],
            "carries": sorted(rp["carries"].values(), key=lambda c: c["ts"], reverse=True)[:10],
            "books": sorted(rp["books"].values(), key=lambda b: b["ts"], reverse=True)[:10],
            "device_info": kid.device_info(),
            "screens": [{"id": s.key, "name": s.name, "level": s.level, "controlled": s.controlled, "guarded": s.guarded, "adult": s.adult,
                         "failed": s.failed} for s in self.screens.values()],
            "adults": {"eller": self.adults("eller"), "og": self.adults("og")},
            "settings": {k: e.settings[k] for k in (
                "screen_time", "session_options", "devices", "free_devices", "carryover_max_per_day", "carryover_bank_max",
                "carryover_expiry_days", "book_bonus_kr")},
        }

    def waiting(self) -> dict[str, int]:
        """Hvor mye som venter på godkjenning hos hvert barn."""
        now = dt_util.utcnow()
        return {k.key: k.waiting(now) for k in self.kids.values()}
