"""Regelmotor for Familie-oppdrag.

Ren Python, ingen Home Assistant-avhengigheter, slik at den kan testes alene.
All tilstand beregnes fra en append-only liste med hendelser (events).
Ingenting her kjenner til passord, tokens eller andre hemmeligheter.
"""
from __future__ import annotations

import copy
import math
import re
import uuid
from datetime import date, datetime, timedelta, timezone, tzinfo

DEFAULT_SETTINGS = {
    "screen_time": True,  # av: oppdrag gir bare penger, og ingen økter, sparing eller bonustid
    "free_minutes_weekday": 20,
    "free_minutes_weekend": 20,
    "daily_max_weekday": 180,
    "daily_max_weekend": 180,
    "money_day_cap": 20,
    "money_week_cap": 100,
    "weekend_tasks_give_minutes": True,
    "weekend_tasks_give_money": False,  # helgens oppdrag teller ikke mot neste uke
    "book_bonus_kr": 50,
    "book_bonus_minutes": 0,
    "carryover_max_per_day": 30,
    "carryover_bank_max": 60,
    "carryover_expiry_days": 7,
    "devices": ["switch", "ps5", "pc", "iphone", "appletv"],
    # Gratisminuttene (free_minutes_*) kan bare brukes på disse enhetene. Opptjent tid, bonus og bank gjelder overalt.
    "free_devices": ["appletv"],
    "device_names": {},
    "session_options": [15, 30, 45, 60],
}

DEFAULT_TASKS = [
    ("matpakke", "Lage egen matpakke før skolen", "Smør og pakk matpakken selv.", 10, 5, "Morgen"),
    ("matboks", "Tømme matboksen etter skolen", "Tøm boksen og sett den i oppvaskmaskinen.", 5, 5, "Etter skolen"),
    ("middag_hjelp", "Hjelpe til med middag", "Hjelp den som lager maten.", 20, 5, "Middag"),
    ("dekke_bord", "Dekke på bordet", "Tallerkener, glass og bestikk til alle.", 10, 5, "Middag"),
    ("rydde_bord", "Rydde av bordet og sette inn i oppvaskmaskinen", "Alt av bordet, riktig i maskinen.", 15, 5, "Middag"),
    ("tomme_oppvask", "Tømme oppvaskmaskinen", "Alt på plass i skap og skuffer.", 20, 5, "Kjøkken"),
    ("sopla", "Gå ut med søpla", "Restavfall og papir, nye poser i bøttene.", 15, 5, "Kjøkken"),
    ("re_seng", "Re opp sengen om morgenen", "Dyne og pute på plass.", 10, 5, "Morgen"),
    ("handle", "Handle", "Hjelp til med handleturen.", 20, 5, "Bonus"),
    ("sette_inn_varer", "Sette inn varer", "Sett varene på plass etter handel.", 10, 5, "Bonus"),
]


class EngineError(Exception):
    """Feil med maskinlesbar kode og en melding barnet/foreldre kan forstå."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def default_tasks() -> dict:
    out = {}
    for tid, name, desc, minutes, kr, cat in DEFAULT_TASKS:
        out[tid] = {
            "id": tid, "name": name, "description": desc, "minutes": minutes, "kr": kr,
            "category": cat, "active": True, "max_per_day": 1, "weekdays_only": False,
        }
    return out


def normalize_title(title: str) -> str:
    t = re.sub(r"[^\wæøåÆØÅ ]", "", title.lower(), flags=re.UNICODE)
    return re.sub(r"\s+", " ", t).strip()


def _utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        raise ValueError("naive datetime")
    return dt.astimezone(timezone.utc)


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


class Engine:
    def __init__(self, tasks: dict | None = None, settings: dict | None = None,
                 events: list | None = None, tz: tzinfo = timezone.utc):
        self.tz = tz  # tidssonen til familien. Dagen, uka og helgen følger den
        self.settings = {**DEFAULT_SETTINGS, **{k: v for k, v in (settings or {}).items() if k != "timezone"}}
        self.tasks = copy.deepcopy(tasks) if tasks is not None else default_tasks()
        self.events: list[dict] = list(events or [])
        self.ready: set[str] = set()  # det i huset som venter på noen nå (se house.py)

    # ---------- hjelpere ----------
    def local_date(self, dt: datetime) -> date:
        return _utc(dt).astimezone(self.tz).date()

    @staticmethod
    def is_weekend(d: date) -> bool:
        return d.weekday() >= 5

    @staticmethod
    def week_start(d: date) -> date:
        return d - timedelta(days=d.weekday())

    def free_minutes(self, d: date) -> int:
        return self.settings["free_minutes_weekend" if self.is_weekend(d) else "free_minutes_weekday"]

    def daily_max(self, d: date) -> int:
        return self.settings["daily_max_weekend" if self.is_weekend(d) else "daily_max_weekday"]

    def _need_screen_time(self) -> None:
        if not self.settings["screen_time"]:
            raise EngineError("uten_skjermtid", "Skjermtid er ikke i bruk.")

    def _event(self, now: datetime, etype: str, **data) -> dict:
        ev = {"id": uuid.uuid4().hex[:12], "ts": _utc(now).isoformat(), "type": etype, **data}
        self.events.append(ev)
        return ev

    # ---------- gjenspilling av hendelser ----------
    def replay(self, now: datetime) -> dict:
        now = _utc(now)
        subs: dict[str, dict] = {}
        sessions: dict[str, dict] = {}
        carries: dict[str, dict] = {}
        books: dict[str, dict] = {}
        payouts: list[dict] = []
        bonuses: list[dict] = []
        for ev in self.events:
            t = ev["type"]
            if t == "nullstilt":
                # Start på null: tidligere regnskap, ventende innsendinger og økter regnes ikke lenger med.
                # Selve loggen beholdes urørt.
                for d in (subs, sessions, carries, books):
                    d.clear()
                payouts.clear()
                bonuses.clear()
            elif t == "task_submitted":
                subs[ev["sid"]] = {**ev, "status": "venter"}
            elif t == "task_approved" and ev["sid"] in subs:
                subs[ev["sid"]].update(status="godkjent", approved_ts=ev["ts"], by=ev["by"],
                                       paid_kr=ev["kr_paid"], paid_min=ev["minutes"])
            elif t == "task_rejected" and ev["sid"] in subs:
                subs[ev["sid"]].update(status="avslatt", reason=ev.get("reason", ""), by=ev["by"])
            elif t == "session_started":
                sessions[ev["session_id"]] = {**ev, "ended": False, "used": 0}
            elif t == "session_ended" and ev["session_id"] in sessions:
                sessions[ev["session_id"]].update(ended=True, used=ev["used_minutes"])
            elif t == "carry_requested":
                carries[ev["rid"]] = {**ev, "status": "venter"}
            elif t == "carry_approved" and ev["rid"] in carries:
                carries[ev["rid"]].update(status="godkjent", minutes=ev["minutes"], approved_ts=ev["ts"])
            elif t == "carry_declined" and ev["rid"] in carries:
                carries[ev["rid"]].update(status="avslatt")
            elif t == "book_submitted":
                books[ev["bid"]] = {**ev, "status": "venter"}
            elif t == "book_approved" and ev["bid"] in books:
                books[ev["bid"]].update(status="godkjent", approved_ts=ev["ts"], kr=ev["kr"], override=ev.get("override", False))
            elif t == "book_declined" and ev["bid"] in books:
                books[ev["bid"]].update(status="avslatt")
            elif t == "payout_marked":
                payouts.append(ev)
            elif t == "bonus_granted":
                bonuses.append(ev)
        # utløpte økter regnes som brukt i sin helhet
        active = None
        for s in sessions.values():
            if s["ended"]:
                continue
            end = _parse(s["ts"]) + timedelta(minutes=s["minutes"])
            if now >= end:
                s.update(ended=True, used=s["minutes"], expired=True)
            else:
                active = s
        return {"subs": subs, "sessions": sessions, "active": active, "carries": carries,
                "books": books, "payouts": payouts, "bonuses": bonuses, "now": now}

    def _day_stats(self, rp: dict) -> dict:
        """Per lokal dato: opptjent, brukt, overført ut, penger."""
        days: dict[date, dict] = {}

        def day(d):
            return days.setdefault(d, {"earned": 0, "used": 0, "used_free": 0, "carry_out": 0, "kr_tasks": 0, "kr_books": 0, "bonus": 0})

        for s in rp["subs"].values():
            if s["status"] == "godkjent":
                d = self.local_date(_parse(s["approved_ts"]))
                day(d)["earned"] += s["paid_min"]
                day(d)["kr_tasks"] += s["paid_kr"]
        for b in rp["books"].values():
            if b["status"] == "godkjent":
                day(self.local_date(_parse(b["approved_ts"])))["kr_books"] += b["kr"]
        for s in rp["sessions"].values():
            d = self.local_date(_parse(s["ts"]))
            if s["ended"]:
                day(d)["used"] += s["used"]
                if s["device"] in self.settings["free_devices"]:
                    day(d)["used_free"] += s["used"]
        for b in rp["bonuses"]:
            day(self.local_date(_parse(b["ts"])))["bonus"] += b["minutes"]
        for c in rp["carries"].values():
            if c["status"] == "godkjent":
                day(self.local_date(_parse(c["approved_ts"])))["carry_out"] += c["minutes"]
        return days

    def _bank(self, rp: dict, today: date, days: dict) -> dict:
        """Beregn bankbeholdning (FIFO) ved å gå gjennom dagene i rekkefølge."""
        lots = []
        for c in rp["carries"].values():
            if c["status"] == "godkjent":
                eff = self.local_date(_parse(c["approved_ts"])) + timedelta(days=1)
                lots.append({"eff": eff, "exp": eff + timedelta(days=self.settings["carryover_expiry_days"]),
                             "left": c["minutes"]})
        lots.sort(key=lambda x: x["exp"])
        if not days:
            return {"lots": lots, "available_today": 0, "total": sum(l["left"] for l in lots)}
        d = min(days)
        while d < today:
            st = days.get(d, {"earned": 0, "used": 0, "carry_out": 0, "bonus": 0})
            base = max(0, self.free_minutes(d) + st["earned"] + st.get("bonus", 0) - st["carry_out"])
            draw = max(0, st["used"] - base)
            for l in lots:
                if draw <= 0:
                    break
                if l["eff"] <= d < l["exp"] and l["left"] > 0:
                    take = min(draw, l["left"])
                    l["left"] -= take
                    draw -= take
            d += timedelta(days=1)
        avail = sum(l["left"] for l in lots if l["eff"] <= today < l["exp"])
        total = sum(l["left"] for l in lots if l["exp"] > today)
        return {"lots": lots, "available_today": avail, "total": total}

    # ---------- oppsummering ----------
    def summary(self, now: datetime) -> dict:
        rp = self.replay(now)
        today = self.local_date(now)
        days = self._day_stats(rp)
        st = days.get(today, {"earned": 0, "used": 0, "used_free": 0, "carry_out": 0, "kr_tasks": 0, "kr_books": 0, "bonus": 0})
        bank = self._bank(rp, today, days)
        base = self.free_minutes(today) + st["earned"]
        # Bonustid fra voksne kommer i tillegg og er ikke begrenset av dagsmaksen
        allowed = min(self.daily_max(today), base + bank["available_today"]) + st["bonus"]
        reserved = 0
        active = rp["active"]
        if active and self.local_date(_parse(active["ts"])) == today:
            reserved = active["minutes"]
        elif active:
            reserved = active["minutes"]
        remaining = max(0, allowed - st["used"] - st["carry_out"] - reserved)
        # Gratisdelen kan bare brukes på free_devices. Resten av tiden gjelder alle enheter.
        free_used = st.get("used_free", 0) + (reserved if active and active["device"] in self.settings["free_devices"] else 0)
        free_left = max(0, self.free_minutes(today) - free_used)
        by_device = {d: (remaining if d in self.settings["free_devices"] else max(0, remaining - free_left))
                     for d in self.settings["devices"]}
        ws = self.week_start(today)
        week_kr_tasks = week_kr_books = 0
        for d, v in days.items():
            if self.week_start(d) == ws:
                week_kr_tasks += v["kr_tasks"]
                week_kr_books += v["kr_books"]
        paid_out = sum(p["amount"] for p in rp["payouts"] if p["week_start"] == ws.isoformat())
        return {
            "today": today.isoformat(), "weekend": self.is_weekend(today),
            "free_minutes": self.free_minutes(today), "earned_minutes": st["earned"], "bonus_minutes": st["bonus"],
            "bank_minutes": bank["available_today"], "allowed_minutes": allowed,
            "daily_max": self.daily_max(today), "used_minutes": st["used"], "reserved_minutes": reserved,
            "carried_out_minutes": st["carry_out"], "remaining_minutes": remaining,
            "free_left_minutes": free_left, "remaining_by_device": by_device,
            "kr_today": st["kr_tasks"], "kr_week_tasks": week_kr_tasks, "kr_week_books": week_kr_books,
            "kr_week_total": week_kr_tasks + week_kr_books, "kr_paid_out_week": paid_out,
            "week_start": ws.isoformat(), "money_day_cap": self.settings["money_day_cap"],
            "money_week_cap": self.settings["money_week_cap"],
            "active_session": None if not active else {
                "session_id": active["session_id"], "device": active["device"], "minutes": active["minutes"],
                "started": active["ts"],
                "ends": (_parse(active["ts"]) + timedelta(minutes=active["minutes"])).isoformat()},
            "bank_total_minutes": bank["total"],
            "screen_time": self.settings["screen_time"],
        }

    # ---------- oppdrag ----------
    def task_list(self, now: datetime) -> list[dict]:
        rp = self.replay(now)
        today = self.local_date(now)
        out = []
        for t in self.tasks.values():
            if not t["active"]:
                continue
            if t.get("weekdays_only") and self.is_weekend(today):
                continue
            n_today = sum(1 for s in rp["subs"].values()
                          if s["task_id"] == t["id"] and s["status"] in ("venter", "godkjent")
                          and self.local_date(_parse(s["ts"])) == today)
            pending = any(s["task_id"] == t["id"] and s["status"] == "venter" for s in rp["subs"].values())
            rejected = any(s["task_id"] == t["id"] and s["status"] == "avslatt"
                           and self.local_date(_parse(s["ts"])) == today for s in rp["subs"].values())
            ready = not t.get("when") or t["when"] in self.ready
            if not ready and not pending and not n_today:  # dukker opp når huset sier fra
                continue
            out.append({**t, "available": ready and n_today < t.get("max_per_day", 1) and not pending, "now": bool(t.get("when")) and ready,
                        "pending": pending, "done_today": n_today, "rejected_today": rejected})
        return out

    def submissions(self, now: datetime, status: str | None = None) -> list[dict]:
        rp = self.replay(now)
        items = [s for s in rp["subs"].values() if status is None or s["status"] == status]
        return sorted(items, key=lambda s: s["ts"], reverse=True)

    def submit_task(self, now: datetime, sid: str, task_id: str, message: str = "", photo: bool = False) -> dict:
        if any(e["type"] == "task_submitted" and e["sid"] == sid for e in self.events):
            return next(e for e in self.events if e["type"] == "task_submitted" and e["sid"] == sid)
        t = self.tasks.get(task_id)
        if not t or not t["active"]:
            raise EngineError("ukjent_oppdrag", "Dette oppdraget finnes ikke eller er slått av.")
        avail = next((x for x in self.task_list(now) if x["id"] == task_id), None)
        if not avail:
            raise EngineError("ikke_i_dag", "Dette oppdraget kan ikke tas i dag.")
        if avail["pending"]:
            raise EngineError("venter_allerede", "Dette oppdraget venter allerede på godkjenning.")
        if not avail["available"]:
            raise EngineError("allerede_gjort", "Du har allerede meldt dette oppdraget i dag.")
        return self._event(now, "task_submitted", sid=sid, task_id=task_id, task_name=t["name"],
                           minutes=t["minutes"], kr=t["kr"], message=message[:200], **({"photo": True} if photo else {}))

    def approve_task(self, now: datetime, sid: str, by: str) -> dict:
        rp = self.replay(now)
        s = rp["subs"].get(sid)
        if not s:
            raise EngineError("ukjent", "Fant ikke denne meldingen.")
        if s["status"] != "venter":
            raise EngineError("allerede_behandlet", "Dette er allerede behandlet av en annen forelder.")
        d = self.local_date(now)
        minutes = s["minutes"] if (not self.is_weekend(d) or self.settings["weekend_tasks_give_minutes"]) else 0
        if not self.settings["screen_time"]:
            minutes = 0
        kr = s["kr"] if (not self.is_weekend(d) or self.settings["weekend_tasks_give_money"]) else 0
        days = self._day_stats(rp)
        day_left = self.settings["money_day_cap"] - days.get(d, {}).get("kr_tasks", 0)
        ws = self.week_start(d)
        wk = sum(v["kr_tasks"] for dd, v in days.items() if self.week_start(dd) == ws)
        week_left = self.settings["money_week_cap"] - wk
        paid = max(0, min(kr, day_left, week_left))
        return self._event(now, "task_approved", sid=sid, by=by, minutes=minutes, kr_paid=paid, kr_asked=s["kr"])

    def reject_task(self, now: datetime, sid: str, by: str, reason: str = "") -> dict:
        s = self.replay(now)["subs"].get(sid)
        if not s:
            raise EngineError("ukjent", "Fant ikke denne meldingen.")
        if s["status"] != "venter":
            raise EngineError("allerede_behandlet", "Dette er allerede behandlet av en annen forelder.")
        return self._event(now, "task_rejected", sid=sid, by=by, reason=reason[:200])

    # ---------- skjermtid-økter ----------
    def start_session(self, now: datetime, device: str, minutes: int) -> dict:
        self._need_screen_time()
        if device not in self.settings["devices"]:
            raise EngineError("ukjent_enhet", "Ukjent enhet.")
        if minutes < 1 or minutes > 600:
            raise EngineError("ugyldig_tid", "Velg et antall minutter.")
        s = self.summary(now)
        if s["active_session"]:
            raise EngineError("okt_pagar", "Du har allerede en økt i gang. Stopp den først.")
        limit = s["remaining_by_device"].get(device, s["remaining_minutes"])
        if minutes > limit:
            if limit < s["remaining_minutes"] and minutes <= s["remaining_minutes"]:
                raise EngineError("gratis_kun_appletv", "Gratistiden kan ikke brukes på denne enheten. Tjen mer tid for å bruke den.")
            raise EngineError("ikke_nok_tid", "Du har ikke nok skjermtid igjen til dette.")
        return self._event(now, "session_started", session_id=uuid.uuid4().hex[:10], device=device,
                           device_name=self.settings["device_names"].get(device, device), minutes=minutes)

    def stop_session(self, now: datetime, by: str = "barn") -> dict:
        rp = self.replay(now)
        a = rp["active"]
        if not a:
            raise EngineError("ingen_okt", "Ingen økt er i gang.")
        elapsed = (_utc(now) - _parse(a["ts"])).total_seconds() / 60
        used = min(a["minutes"], max(1, math.ceil(elapsed)))
        return self._event(now, "session_ended", session_id=a["session_id"], used_minutes=used, reason="stoppet", by=by)

    def tick(self, now: datetime) -> list[dict]:
        """Skriv hendelser for utløpte økter (kalles jevnlig av integrasjonen)."""
        out = []
        for s in self.replay(now)["sessions"].values():
            if s.get("expired") and not any(
                    e["type"] == "session_ended" and e["session_id"] == s["session_id"] for e in self.events):
                end = _parse(s["ts"]) + timedelta(minutes=s["minutes"])
                out.append(self._event(end, "session_ended", session_id=s["session_id"],
                                       used_minutes=s["minutes"], reason="utlopt", by="system"))
        return out

    # ---------- overføring ----------
    def request_carryover(self, now: datetime, minutes: int) -> dict:
        self._need_screen_time()
        if minutes <= 0 or minutes % 5:
            raise EngineError("ugyldig_tid", "Velg et antall minutter som går opp i 5.")
        rp = self.replay(now)
        if any(c["status"] == "venter" for c in rp["carries"].values()):
            raise EngineError("venter_allerede", "Du har allerede en forespørsel som venter.")
        s = self.summary(now)
        if minutes > self.settings["carryover_max_per_day"]:
            raise EngineError("for_mye", "Du kan høyst overføre %d minutter om dagen." % self.settings["carryover_max_per_day"])
        if minutes > s["remaining_minutes"]:
            raise EngineError("ikke_nok_tid", "Du har ikke så mye tid igjen i dag.")
        if s["bank_total_minutes"] + minutes > self.settings["carryover_bank_max"]:
            raise EngineError("banken_full", "Banken kan ikke bli større enn %d minutter." % self.settings["carryover_bank_max"])
        return self._event(now, "carry_requested", rid=uuid.uuid4().hex[:10], minutes=minutes)

    def decide_carryover(self, now: datetime, rid: str, by: str, approve: bool) -> dict:
        rp = self.replay(now)
        c = rp["carries"].get(rid)
        if not c:
            raise EngineError("ukjent", "Fant ikke forespørselen.")
        if c["status"] != "venter":
            raise EngineError("allerede_behandlet", "Dette er allerede behandlet.")
        if not approve:
            return self._event(now, "carry_declined", rid=rid, by=by)
        self._need_screen_time()
        s = self.summary(now)
        if c["minutes"] > s["remaining_minutes"]:
            raise EngineError("ikke_nok_tid", "Det er ikke så mye tid igjen i dag lenger.")
        return self._event(now, "carry_approved", rid=rid, by=by, minutes=c["minutes"])

    # ---------- bokbonus ----------
    def submit_book(self, now: datetime, title: str) -> dict:
        n = normalize_title(title)
        if not n:
            raise EngineError("tom_tittel", "Skriv tittelen på boka.")
        rp = self.replay(now)
        if any(b["status"] == "venter" for b in rp["books"].values()):
            raise EngineError("venter_allerede", "En bok venter allerede på godkjenning.")
        dup = any(b["status"] == "godkjent" and b["norm"] == n for b in rp["books"].values())
        return self._event(now, "book_submitted", bid=uuid.uuid4().hex[:10], title=title.strip()[:120], norm=n, duplicate=dup)

    def decide_book(self, now: datetime, bid: str, by: str, approve: bool, override: bool = False) -> dict:
        b = self.replay(now)["books"].get(bid)
        if not b:
            raise EngineError("ukjent", "Fant ikke boka.")
        if b["status"] != "venter":
            raise EngineError("allerede_behandlet", "Dette er allerede behandlet.")
        if not approve:
            return self._event(now, "book_declined", bid=bid, by=by)
        if b["duplicate"] and not override:
            raise EngineError("duplikat", "Denne boka er godkjent før. Godkjenn som ny lesing hvis det stemmer.")
        return self._event(now, "book_approved", bid=bid, by=by, kr=self.settings["book_bonus_kr"], override=bool(b["duplicate"]))

    # ---------- bonustid fra voksne ----------
    def grant_bonus(self, now: datetime, minutes: int, reason: str, by: str) -> dict:
        """Voksne gir barnet ekstra skjermtid i dag. Kommer i tillegg til dagsmaksen og følger ikke med til i morgen."""
        self._need_screen_time()
        if not isinstance(minutes, int) or minutes < 5 or minutes > 120 or minutes % 5:
            raise EngineError("ugyldig_tid", "Velg 5 til 120 minutter, i steg på 5.")
        return self._event(now, "bonus_granted", bid=uuid.uuid4().hex[:10], minutes=minutes,
                           reason=(reason or "").strip()[:100], by=by)

    # ---------- utbetaling ----------
    def mark_payout(self, now: datetime, by: str) -> dict:
        s = self.summary(now)
        owed = s["kr_week_total"] - s["kr_paid_out_week"]
        if owed <= 0:
            raise EngineError("ingenting", "Det er ingenting å betale ut denne uka.")
        return self._event(now, "payout_marked", week_start=s["week_start"], amount=owed, by=by)

    def reset_all(self, now: datetime, by: str) -> dict:
        """Nullstill skjermtid, sparing, penger og ventende innsendinger. Loggen beholdes."""
        return self._event(now, "nullstilt", by=by)

    # ---------- oppdragsadministrasjon (foreldre) ----------
    def upsert_task(self, now: datetime, task: dict, by: str) -> dict:
        name = (task.get("name") or "").strip()
        if not name:
            raise EngineError("mangler_navn", "Skriv et navn på oppdraget.")
        tid = task.get("id") or re.sub(r"\W+", "_", normalize_title(name))[:30] or uuid.uuid4().hex[:8]
        if not task.get("id") and tid in self.tasks and normalize_title(self.tasks[tid]["name"]) != normalize_title(name):
            tid = f"{tid[:24]}_{uuid.uuid4().hex[:4]}"  # et annet oppdrag har fått nytt navn, og har denne id-en fra før
        old = self.tasks.get(tid, {})
        new = {"id": tid, "name": name, "description": task.get("description", old.get("description", "")),
               "minutes": max(0, int(task.get("minutes", old.get("minutes", 0)))),
               "kr": max(0, int(task.get("kr", old.get("kr", 0)))),
               "category": task.get("category", old.get("category", "")),
               "active": bool(task.get("active", old.get("active", True))),
               "max_per_day": max(1, int(task.get("max_per_day", old.get("max_per_day", 1)))),
               "weekdays_only": bool(task.get("weekdays_only", old.get("weekdays_only", False)))}
        if task.get("photo", old.get("photo")):  # bare når en voksen har slått det på
            new["photo"] = True
        if when := task.get("when", old.get("when")):
            new["when"] = str(when)[:20]
        self.tasks[tid] = new
        self._event(now, "task_config_changed", task_id=tid, by=by, new=new, old=old or None)
        return new

    def delete_task(self, now: datetime, tid: str, by: str) -> None:
        old = self.tasks.pop(tid, None)
        if old is None:
            raise EngineError("ukjent_oppdrag", "Fant ikke oppdraget.")
        self._event(now, "task_deleted", task_id=tid, by=by, old=old)
