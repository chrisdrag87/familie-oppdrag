"""Kobler regelmotoren til Home Assistant: lagring, historikkfil, varsler og tilgang."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import secrets
import time
from datetime import datetime
from typing import Any, Callable

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CHILD_NOTIFY, WARN_MINUTES,
    CONF_CHILD, CONF_NOTIFY, CONF_PARENTS, DEFAULT_CHILD, EVENT_NAME, HISTORY_DIR,
    HISTORY_FILE, STORAGE_KEY, STORAGE_VERSION,
)
from .engine import Engine, EngineError, default_tasks

_LOGGER = logging.getLogger(__name__)
PANEL_PATH = "/familie-oppdrag"
# Ærlig status per enhet. "aeresord" = systemet kan ikke stoppe enheten selv (ennå); "automatisk" = huset låser enheten når tiden er ute.
DEVICE_INFO = {
    "switch": {"name": "Nintendo Switch", "level": "automatisk", "planned": "automatisk"},
    "ps5": {"name": "PlayStation 5", "level": "aeresord", "planned": "delvis"},
    "pc": {"name": "PC", "level": "aeresord", "planned": "delvis"},
    "iphone": {"name": "iPhone", "level": "aeresord", "planned": "med foreldrehjelp"},
}
CONFIG_EVENT_TYPES = {"task_config_changed", "task_deleted"}


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class Manager:
    def __init__(self, hass: HomeAssistant, options: dict[str, Any]):
        self.hass = hass
        self.options = options
        self._store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._lock = asyncio.Lock()
        self.engine = Engine()
        self.tokens: list[dict] = []
        self.history_path = hass.config.path(HISTORY_DIR, HISTORY_FILE)
        self.failed_token_attempts = 0
        self._pairings: dict[str, dict] = {}  # kode -> {name, expires}
        self._pair_fail: list[float] = []
        self._listeners: list[Callable[[], None]] = []
        self._warned: set[str] = set()  # økter som allerede har fått 10-minuttersvarsel

    # ---------- oppstart ----------
    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        tasks = data.get("tasks") or default_tasks()
        events = await self.hass.async_add_executor_job(self._read_history)
        self.engine = Engine(tasks=tasks, settings=data.get("settings"), events=events)
        self.tokens = data.get("tokens", [])
        if not data:
            await self._save_store()

    def _read_history(self) -> list[dict]:
        out: list[dict] = []
        try:
            with open(self.history_path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        _LOGGER.warning("Hopper over ødelagt linje %s i historikkfilen", n)
        except FileNotFoundError:
            pass
        return out

    def _append_history(self, events: list[dict]) -> None:
        import os
        os.makedirs(os.path.dirname(self.history_path), exist_ok=True)
        with open(self.history_path, "a", encoding="utf-8") as f:
            for ev in events:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())

    async def _save_store(self) -> None:
        await self._store.async_save({
            "tasks": self.engine.tasks, "settings": self.engine.settings, "tokens": self.tokens,
        })

    # ---------- tilgang ----------
    @property
    def child_name(self) -> str:
        return self.options.get(CONF_CHILD) or DEFAULT_CHILD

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

    def create_token(self, name: str) -> str:
        token = secrets.token_urlsafe(32)
        self.tokens.append({"id": secrets.token_hex(4), "name": name[:40], "hash": _hash(token),
                            "created": dt_util.utcnow().isoformat(), "revoked": False})
        return token

    # ---------- paring (kort engangskode i stedet for å skrive en lang nøkkel) ----------
    def create_pairing(self, name: str) -> dict:
        code = f"{secrets.randbelow(10**6):06d}"
        self._pairings[code] = {"name": name[:40], "expires": time.time() + 600}
        return {"code": code, "valid_minutes": 10}

    def redeem_pairing(self, code: str) -> str | None:
        """Bytt en gyldig engangskode mot en enhetsnøkkel. Låses etter 5 feil på 10 minutter."""
        now = time.time()
        self._pair_fail = [t for t in self._pair_fail if now - t < 600]
        self._pairings = {c: p for c, p in self._pairings.items() if p["expires"] > now}
        if len(self._pair_fail) >= 5:
            return None
        p = self._pairings.pop(str(code).strip(), None)
        if p is None:
            self._pair_fail.append(now)
            return None
        return self.create_token(p["name"])

    def verify_token(self, token: str | None) -> dict | None:
        if not token:
            return None
        h = _hash(token)
        for t in self.tokens:
            if not t["revoked"] and hmac.compare_digest(t["hash"], h):
                return t
        self.failed_token_attempts += 1
        return None

    # ---------- handlinger ----------
    def add_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        """Entiteter melder seg her og oppdateres etter hver handling og hvert tikk."""
        self._listeners.append(cb)

        def _remove() -> None:
            if cb in self._listeners:
                self._listeners.remove(cb)
        return _remove

    def _notify_listeners(self) -> None:
        for cb in list(self._listeners):
            try:
                cb()
            except Exception:  # noqa: BLE001 - en feil i en entitet skal aldri velte regnskapet
                _LOGGER.warning("Feil i entitetsoppdatering", exc_info=True)

    async def act(self, fn: Callable[[Engine, datetime], Any]) -> Any:
        """Kjør én regelmotor-handling atomisk, lagre nye hendelser og send varsler."""
        async with self._lock:
            before = len(self.engine.events)
            result = fn(self.engine, dt_util.utcnow())
            new = self.engine.events[before:]
            if new:
                await self.hass.async_add_executor_job(self._append_history, new)
                if any(e["type"] in CONFIG_EVENT_TYPES for e in new):
                    await self._save_store()
        for ev in new:
            self.hass.bus.async_fire(EVENT_NAME, {"event": ev})
            await self._after_event(ev)
        self._notify_listeners()
        return result

    async def save_tokens(self) -> None:
        async with self._lock:
            await self._save_store()

    # ---------- varsler til foreldre ----------
    def _notify_targets(self) -> list[str]:
        raw = self.options.get(CONF_NOTIFY) or ""
        return [s.strip().replace("notify.", "") for s in raw.split(",") if s.strip()]

    async def _notify(self, data: dict) -> None:
        if data.get("message") != "clear_notification":
            # Trykk på varselet åpner foreldrepanelet «Oppdrag» (iOS bruker url, Android clickAction).
            d = data.setdefault("data", {})
            d.setdefault("url", PANEL_PATH)
            d.setdefault("clickAction", PANEL_PATH)
        for svc in self._notify_targets():
            try:
                await self.hass.services.async_call("notify", svc, data, blocking=False)
            except Exception:  # noqa: BLE001 - varsling skal aldri velte regnskapet
                _LOGGER.warning("Klarte ikke å sende varsel via notify.%s", svc, exc_info=True)

    # ---------- tidskritiske varsler til barnets telefon ----------
    def _child_targets(self) -> list[str]:
        raw = self.options.get(CONF_CHILD_NOTIFY) or ""
        return [x.strip().replace("notify.", "") for x in raw.split(",") if x.strip()]

    async def _notify_child(self, title: str, message: str) -> None:
        data = {"title": title, "message": message, "data": {
            "tag": "fo_barn_okt", "group": "familie_oppdrag_barn",
            "push": {"interruption-level": "time-sensitive"}}}   # iOS: kommer gjennom fokusmodus
        for svc in self._child_targets():
            try:
                await self.hass.services.async_call("notify", svc, data, blocking=False)
            except Exception:  # noqa: BLE001 - varsling skal aldri velte regnskapet
                _LOGGER.warning("Klarte ikke å sende varsel til barnet via notify.%s", svc, exc_info=True)

    async def _clear_child(self) -> None:
        for svc in self._child_targets():
            try:
                await self.hass.services.async_call(
                    "notify", svc, {"message": "clear_notification", "data": {"tag": "fo_barn_okt"}}, blocking=False)
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Klarte ikke å fjerne barnevarsel via notify.%s", svc, exc_info=True)

    async def check_warnings(self) -> None:
        """Kalles hvert 30. sekund: varsle når det er 10 min igjen av en lang nok økt.

        Sender alltid hendelsen `session_warning` på bussen (for automasjoner, f.eks. tale på en høyttaler),
        og varsler barnets telefon hvis den er satt opp.
        """
        s = self.engine.summary(dt_util.utcnow())
        a = s.get("active_session")
        if not a or a["session_id"] in self._warned or a["minutes"] <= WARN_MINUTES:
            return
        left = (datetime.fromisoformat(a["ends"]) - dt_util.utcnow()).total_seconds()
        if left <= WARN_MINUTES * 60:
            self._warned.add(a["session_id"])
            mins = max(1, round(left / 60))
            self.hass.bus.async_fire(EVENT_NAME, {"event": {
                "type": "session_warning", "session_id": a["session_id"], "device": a.get("device"), "minutes_left": mins}})
            await self._notify_child("Skjermtid: snart ferdig", f"Det er {mins} minutter igjen av økten din.")

    async def _after_event(self, ev: dict) -> None:
        t = ev["type"]
        if t == "session_ended":
            age = (dt_util.utcnow() - datetime.fromisoformat(ev["ts"])).total_seconds()
            if ev.get("reason") == "utlopt" and age > 300:
                pass   # gammel økt som utløp mens HA var nede: ikke send utdatert varsel
            elif ev.get("reason") == "utlopt":
                left = self.engine.summary(dt_util.utcnow())["remaining_minutes"]
                if left <= 0:
                    await self._notify_child("Skjermtiden er tom", "Du har ikke mer skjermtid i dag. Stopp og legg bort skjermen.")
                else:
                    await self._notify_child("Tiden er ute", "Økten din er ferdig. Stopp nå.")
            else:
                await self._clear_child()   # stoppet selv: fjern gammelt varsel
        kid = self.child_name
        local = dt_util.as_local(datetime.fromisoformat(ev["ts"])).strftime("%H:%M")
        if t == "task_submitted":
            msg = f"Kl. {local}. Belønning: +{ev['minutes']} min, +{ev['kr']} kr."
            if ev.get("message"):
                msg += f" {kid} skriver: «{ev['message']}»"
            await self._notify({"title": f"{kid} har meldt ferdig: {ev['task_name']}", "message": msg, "data": {
                "tag": f"fo_{ev['sid']}", "group": "familie_oppdrag",
                "actions": [{"action": f"FO_OK_{ev['sid']}", "title": "Godkjenn"},
                            {"action": f"FO_NO_{ev['sid']}", "title": "Ikke ferdig", "destructive": True}]}})
        elif t == "carry_requested":
            await self._notify({"title": f"{kid} ber om å overføre tid", "message": f"{ev['minutes']} min til i morgen.", "data": {
                "tag": f"fo_{ev['rid']}", "group": "familie_oppdrag",
                "actions": [{"action": f"FO_COK_{ev['rid']}", "title": "Godkjenn"},
                            {"action": f"FO_CNO_{ev['rid']}", "title": "Avslå", "destructive": True}]}})
        elif t == "book_submitted":
            extra = " Boka er registrert før." if ev.get("duplicate") else ""
            await self._notify({"title": f"{kid} har lest en bok", "message": f"«{ev['title']}».{extra}", "data": {
                "tag": f"fo_{ev['bid']}", "group": "familie_oppdrag",
                "actions": [{"action": f"FO_BOK_{ev['bid']}", "title": "Godkjenn som ny lesing" if ev.get("duplicate") else "Godkjenn"},
                            {"action": f"FO_BNO_{ev['bid']}", "title": "Avslå", "destructive": True}]}})
        elif t == "bonus_granted":
            why = f" ({ev['reason']})" if ev.get("reason") else ""
            await self._notify_child("Bonustid!", f"Du fikk {ev['minutes']} minutter ekstra skjermtid{why}.")
        elif t in ("task_approved", "task_rejected"):
            await self._clear(f"fo_{ev['sid']}")
        elif t in ("carry_approved", "carry_declined"):
            await self._clear(f"fo_{ev['rid']}")
        elif t in ("book_approved", "book_declined"):
            await self._clear(f"fo_{ev['bid']}")

    async def _clear(self, tag: str) -> None:
        await self._notify({"message": "clear_notification", "data": {"tag": tag}})

    # ---------- visning ----------
    def snapshot(self, now: datetime | None = None) -> dict:
        now = now or dt_util.utcnow()
        e = self.engine
        subs = e.submissions(now)[:30]
        rp = e.replay(now)
        return {
            "child": self.child_name, "now": now.isoformat(),
            "summary": e.summary(now), "tasks": e.task_list(now), "submissions": subs,
            "carries": sorted(rp["carries"].values(), key=lambda c: c["ts"], reverse=True)[:10],
            "books": sorted(rp["books"].values(), key=lambda b: b["ts"], reverse=True)[:10],
            "device_info": DEVICE_INFO,
            "settings": {k: e.settings[k] for k in ("session_options", "devices", "carryover_max_per_day",
                                                   "carryover_bank_max", "carryover_expiry_days", "book_bonus_kr")},
        }

    def history(self, limit: int = 60) -> list[dict]:
        keep = {"task_submitted", "task_approved", "task_rejected", "session_started", "session_ended",
                "carry_requested", "carry_approved", "carry_declined", "book_submitted", "book_approved",
                "book_declined", "payout_marked", "bonus_granted", "nullstilt"}
        return [e for e in reversed(self.engine.events) if e["type"] in keep][:limit]
