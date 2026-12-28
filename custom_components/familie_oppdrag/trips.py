"""Hvem kjører, og når må vi gå? Ren Python, uten Home Assistant.

Det familien bestemmer om en aktivitet (hvor lang tid turen tar, og hva som skal være med), gjelder hver gang den kommer.
Hvem som kjører, velges for hver gang, eller som fast sjåfør.
"""
from __future__ import annotations

import hashlib
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from . import stay
from .engine import EngineError

if TYPE_CHECKING:
    from .board import Board

MAX_WALK = 240
MAX_BRING = 12
MAX_KNOWN = 200
TRAVEL = 15  # så lenge regnes en tur å ta når familien ikke har sagt noe
AFTER = 10  # så lenge står «nå må dere gå» på tavla
WET = ("rain", "pour", "snow", "hail", "lightning-rainy")
SETTINGS: dict[str, Any] = {"auto": False, "remind": True, "time": "20:00", "sent": None, "lead": 20, "light": None, "speaker": None, "phone": None, "places": True, "mode": "bil",
                            "locate": None, "locate_who": [], "maps": "egen"}
WAYS = ("bil", "buss", "sykkel", "gange")
LOCATE = (30, 60, 90, 120)  # så lenge før avtalen sjekkes det hvor telefonen er


def activity(e: dict[str, Any]) -> str:
    """Den samme aktiviteten hver uke: tittelen og hvem den gjelder."""
    return f"{str(e.get('title') or '').strip().casefold()[:120]}|{','.join(sorted(str(p) for p in e.get('people') or []))}"


def occasion(e: dict[str, Any]) -> str:
    return f"{activity(e)}@{str(e.get('start'))[:16]}"


def token(text: str) -> str:
    return hashlib.sha1(text.encode()).hexdigest()[:12]  # noqa: S324 - bare en kort nøkkel


def is_kid(person: dict[str, Any]) -> bool:
    return bool(person.get("kid") or person.get("school"))


def _minutes(value: Any, top: int) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError) as err:
        raise EngineError("ugyldig_tid", "Sjekk tiden.") from err
    if not 0 <= n <= top:
        raise EngineError("ugyldig_tid", "Sjekk tiden.")
    return n


def _check(body: dict[str, Any]) -> None:
    """Avtalen må ha en tittel og et klokkeslett."""
    try:
        ok = bool(str(body.get("title") or "").strip()) and isinstance(body.get("people"), list) and datetime.fromisoformat(str(body.get("start"))).tzinfo
    except ValueError:
        ok = False
    if not ok:
        raise EngineError("ukjent_avtale", "Fant ikke avtalen.")


# ---------- det familien bestemmer ----------
def save(board: Board, body: dict[str, Any]) -> None:
    from .board import clean
    _check(body)
    key, item = activity(body), {}
    walk = body.get("walk")
    item["walk"] = None if walk is None else _minutes(walk, MAX_WALK)
    item["bring"] = list(dict.fromkeys(x for x in (clean(i, 60) for i in (body.get("bring") or [])[:MAX_BRING]) if x))
    chosen = body["usual"] if isinstance(body.get("usual"), dict) else {}
    usual = _driver(board, chosen.get("who"), chosen.get("name"))
    old = board.trips.pop(key, {})
    item["need"] = (None if body["need"] is None else bool(body["need"])) if "need" in body else old.get("need")
    if "need" in body and item["walk"] is None and not item["bring"] and not body.get("usual"):  # turen tas bort, med alle som har sagt ja
        board.drivers = {k: v for k, v in board.drivers.items() if k.rsplit("@", 1)[0] != key}
    item["usual"] = old.get("usual")
    if "usual" in body:  # alt om turen lagres i ett
        item["usual"] = usual
        if item["usual"] != old.get("usual"):
            board.drivers.pop(occasion(body), None)
    item["mode"] = body["mode"] if body.get("mode") in WAYS else None if "mode" in body else old.get("mode")
    if item["walk"] is not None or item["bring"] or item["need"] is not None or item["usual"] or item["mode"]:
        board.trips[key] = item
    while len(board.trips) > MAX_KNOWN:
        del board.trips[next(iter(board.trips))]


def set_way(board: Board, event: dict[str, Any], walk: Any, mode: Any, before: Any = None) -> None:
    """Det som ble valgt da avtalen ble laget: når dere må gå, og hvordan. Sjåfør og ting som skal med, står som før, også når avtalen får et nytt navn."""
    _check(event)
    old = activity(before) if isinstance(before, dict) and isinstance(before.get("people"), list) else activity(event)
    known = board.trips.get(activity(event)) or board.trips.get(old) or {}
    if old != activity(event) and before and not before.get("repeats"):
        board.trips.pop(old, None)
    save(board, {**event, "walk": walk, "mode": mode, "bring": known.get("bring") or [], "need": known.get("need"), "usual": known.get("usual") or None})


def _driver(board: Board, who: Any, name: Any) -> dict[str, Any] | None:
    from .board import clean
    name = clean(name, 40)
    if any(p["id"] == who for p in board.people) or who in ("self", "none"):
        return {"who": who}
    if who == "other":
        if not name:
            raise EngineError("mangler_navn", "Skriv et navn.")
        return {"who": "other", "name": name}
    if who:
        raise EngineError("ukjent_person", "Ukjent person.")
    return None


def set_driver(board: Board, body: dict[str, Any]) -> None:
    """«who» er en i familien, «self» når barnet går selv, «other» med navn, «none» når ingen trenger å kjøre, eller tomt når det er åpent igjen."""
    _check(body)
    driver = _driver(board, body.get("who"), body.get("name"))
    key, at = activity(body), occasion(body)
    known = board.trips.get(key) or {"walk": None, "bring": [], "need": None, "usual": None}
    if body.get("always"):
        board.trips[key] = {**known, "usual": driver}
        board.drivers.pop(at, None)
        return
    if driver:
        board.drivers[at] = driver
    elif known["usual"]:
        board.drivers[at] = {"who": None}  # åpent denne gangen, selv om noen kjører til vanlig
    else:
        board.drivers.pop(at, None)


def set_settings(board: Board, body: dict[str, Any]) -> None:
    from .board import Board as B
    def entity(value: Any, domain: str) -> str | None:
        value = str(value or "")
        return value if value.startswith(domain + ".") and value[len(domain) + 1:].replace("_", "").isalnum() else None
    at = B._clock(body.get("time") or "20:00")
    board.drive = {"auto": bool(body.get("auto")), "remind": bool(body.get("remind")), "time": at, "sent": board.drive["sent"] if at == board.drive["time"] else None,  # et nytt klokkeslett gjelder samme kveld
                   "lead": max(5, _minutes(body.get("lead") or 20, 90)), "light": entity(body.get("light"), "light"), "speaker": entity(body.get("speaker"), "media_player"), "phone": body.get("phone") if body.get("phone") in ("snart", "naa", "begge") else None,
                   "places": body.get("places") is not False, "mode": body.get("mode") if body.get("mode") in WAYS else "bil",
                   "locate": body.get("locate") if body.get("locate") in LOCATE else None, "locate_who": [p["id"] for p in board.people if p["id"] in (body.get("locate_who") or [])], "maps": body.get("maps") if body.get("maps") in ("egen", "google", "waze") else "egen"}


def forget_person(board: Board, ident: str) -> None:
    board.drivers = {k: v for k, v in board.drivers.items() if v["who"] != ident}
    board.drive["locate_who"] = [i for i in board.drive["locate_who"] if i != ident]
    for t in board.trips.values():
        if (t.get("usual") or {}).get("who") == ident:
            t["usual"] = None


def prune(board: Board, today: date) -> None:
    old = (today - timedelta(days=2)).isoformat()
    board.drivers = {k: v for k, v in board.drivers.items() if k.rsplit("@", 1)[-1][:10] >= old}


# ---------- det tavla viser ----------
def _timed(e: dict[str, Any]) -> bool:
    return not e.get("all_day") and not e.get("free")


def add(board: Board, events: list[dict[str, Any]], hours: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Legg «trip» på avtalene som har noe å si: sjåfør, når dere må gå, og hva som skal være med."""
    kids = {p["id"] for p in board.people if is_kid(p)}
    names = {p["id"]: p["name"] for p in board.people}
    wet = [datetime.fromisoformat(h["time"]) for h in hours if any(w in str(h.get("condition")) for w in WET)]
    out, windows = [], []
    for e in events:
        if not _timed(e) or e.get("private"):  # «Opptatt» er ikke noe å planlegge rundt
            out.append(e)
            continue
        known, own = board.trips.get(activity(e)) or {}, board.drivers.get(occasion(e))
        start, end = datetime.fromisoformat(e["start"]), datetime.fromisoformat(e["end"])
        # Barnet er i det andre hjemmet. Skole og faste treninger følges opp derfra, men en forestilling vil begge ha med seg
        if not own and (e.get("school") or e.get("repeats")) and stay.gone(board.people, e.get("people") or [], start.date(), start.time()):
            out.append(e)
            continue
        driver = own or known.get("usual") or {}
        who = driver.get("who") if driver.get("who") in names or driver.get("who") in ("self", "other", "none") else None
        need = known.get("need")
        if need is None:
            need = bool(board.drive["auto"] and e.get("place") and not e.get("school") and e.get("people") and set(e["people"]) <= kids)
        need = bool(need or who in names or who == "other") and who != "none"
        walk = known.get("walk")
        usual = known.get("usual") if (known.get("usual") or {}).get("who") in (*names, "self", "other", "none") else None
        trip: dict[str, Any] = {"need": need, "who": who, "name": names.get(who) or driver.get("name"), "usual": bool(usual), "always": usual, "walk": walk, "mode": known.get("mode")}
        done = board.done.get(start.date().isoformat(), [])
        bring = [{"id": token(activity(e) + "+" + x), "text": x} for x in known.get("bring") or []]
        trip["bring"] = [{**b, "done": b["id"] in done} for b in bring]
        if e.get("school"):  # skolesekken er det som alt står på huskelista
            trip["bring"] += [{"id": r["id"], "text": r["text"], "done": r["done"]} for r in board.pack(start.date()) if r["person"] in e["people"]]
        if walk is not None:
            leave = start - timedelta(minutes=walk)
            trip.update(leave=leave.isoformat(), gone=token(occasion(e)) in done, wet=any(leave - timedelta(hours=1) < w <= end for w in wet))
        item = {**e, "trip": trip}
        if who in names:
            windows.append((who, start - timedelta(minutes=walk if walk is not None else TRAVEL), start, item))
        out.append(item if need or who or known or trip["bring"] else e)
    for who, a, b, item in windows:
        clash = [i["title"] for w, c, d, i in windows if i is not item and w == who and a < d and c < b and not (i.get("place") and i.get("place") == item.get("place"))]
        clash += [x["title"] for x in events if _timed(x) and who in (x.get("people") or []) and occasion(x) != occasion(item) and not x.get("school")
                  and a < datetime.fromisoformat(x["end"]) and datetime.fromisoformat(x["start"]) < b]
        if clash:
            item["trip"]["clash"] = list(dict.fromkeys(clash))
    return out


def view(board: Board) -> dict[str, Any]:
    return {"lead": board.drive["lead"]}


# ---------- varsler ----------
def remind_due(board: Board, now: datetime) -> bool:
    from datetime import time
    d = board.drive
    if not d["remind"] or d["sent"] == now.date().isoformat():
        return False
    at = datetime.combine(now.date(), time.fromisoformat(d["time"]), now.tzinfo)
    return at <= now < at + timedelta(hours=3)


def open_trips(events: list[dict[str, Any]], day: date) -> list[dict[str, Any]]:
    """Turene en dag der ingen har sagt ja, eller der sjåføren skal være to steder."""
    found = [e for e in events if e.get("trip") and str(e["start"])[:10] == day.isoformat() and ((e["trip"]["need"] and not e["trip"]["who"]) or e["trip"].get("clash"))]
    return sorted(found, key=lambda e: e["start"])


PHASES = (("snart", None), ("fem", 5), ("naa", 0))


def headline(title: str, names: str) -> str:
    """«Alex: Håndball». Står navnet allerede i avtalen, gjentas det ikke."""
    return title if not names or names.casefold() in title.casefold() else f"{names}: {title}"


def leaving(board: Board, events: list[dict[str, Any]], before: datetime, now: datetime) -> list[tuple[str, dict[str, Any]]]:
    """Det som skjedde siden sist: snart, om fem minutter, eller nå. Har noen trykket «Vi har gått», skjer ingenting."""
    out = []
    for e in events:
        t = e.get("trip") or {}
        if not t.get("leave") or t.get("gone"):
            continue
        leave = datetime.fromisoformat(t["leave"])
        for name, minutes in PHASES:
            if minutes is None:
                minutes = board.drive["lead"]
            elif name == "fem" and board.drive["lead"] <= 5:
                continue
            if before < leave - timedelta(minutes=minutes) <= now:
                out.append((name, e))
    return out


def to_locate(board: Board, events: list[dict[str, Any]], before: datetime, now: datetime) -> list[tuple[dict[str, Any], str]]:
    """Avtalene som nærmer seg, og hvem det skal sjekkes for: den som har avtalen, og den som kjører."""
    d, out = board.drive, []
    if not d["locate"] or not d["places"]:
        return []
    for e in events:
        if not _timed(e) or e.get("private") or e.get("school") or not e.get("place") or (e.get("trip") or {}).get("gone"):
            continue
        start = datetime.fromisoformat(e["start"])
        if before < start - timedelta(minutes=d["locate"]) <= now < start:
            out += [(e, i) for i in d["locate_who"] if i in e["people"] or i == (e.get("trip") or {}).get("who")]
    return out
