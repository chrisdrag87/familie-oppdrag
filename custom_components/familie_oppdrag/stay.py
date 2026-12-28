"""Når er barnet her? For familier der barna har to hjem. Ren Python, uten Home Assistant.

Et opplegg er {"kind": "uker" eller "helger", "even": partallsuker eller ikke, "day": byttedagen, "extra": faste ukedager i tillegg}.
Unntakene er perioder, og går foran. Byttedagene regnes som dager her, både når barnet kommer og når det drar.
"at" er når på dagen de bytter: "skole" (barnet går til skolen fra det ene hjemmet, og kommer til det andre etterpå) eller et klokkeslett.
"""
from __future__ import annotations

import re
import secrets
from datetime import date, datetime, time, timedelta
from typing import Any

from .engine import EngineError

MAX_SWAPS = 40
WEEK = timedelta(days=7)


def _week(day: date) -> date:
    return day - timedelta(days=day.weekday())


def _periods(plan: dict[str, Any], monday: date) -> list[tuple[date, date]]:
    """Perioden som hører til uka, hvis barnet er her da. Byttes det fredag til søndag, er det før uka begynner."""
    if (monday.isocalendar().week % 2 == 0) != plan["even"]:
        return []
    if plan["kind"] == "helger":
        return [(monday + timedelta(days=plan["day"]), monday + timedelta(days=plan["until"]))]
    first = monday + timedelta(days=plan["day"] - (7 if plan["day"] >= 4 else 0))
    return [(first, first + WEEK)]


def here(person: dict[str, Any], day: date) -> bool:
    stay = person.get("stay") or {}
    iso = day.isoformat()
    if swap := next((s for s in reversed(stay.get("swaps") or []) if s["first"] <= iso <= s["last"]), None):
        return swap["here"]
    plan = stay.get("plan")
    if not plan or day.weekday() in plan.get("extra", []):
        return True
    monday = _week(day)
    return any(a <= day <= b for m in (monday - WEEK, monday, monday + WEEK) for a, b in _periods(plan, m))


def _swap_time(person: dict[str, Any], day: date, comes: bool) -> time | None:
    at = ((person.get("stay") or {}).get("plan") or {}).get("at") or "skole"
    if at != "skole":
        return time.fromisoformat(at)
    hours = (person.get("school") or {}).get(str(day.weekday()))
    return time.fromisoformat(hours[-1] if comes else hours[0]) if hours else None


def here_at(person: dict[str, Any], day: date, at: time) -> bool:
    if not here(person, day):
        return False
    if not person.get("stay"):
        return True
    if not here(person, day - timedelta(days=1)) and (t := _swap_time(person, day, True)) and at < t:
        return False
    return not (not here(person, day + timedelta(days=1)) and (t := _swap_time(person, day, False)) and at > t)


def back(person: dict[str, Any], day: date) -> date | None:
    """Dagen barnet kommer, når det ikke er her."""
    return next((d for n in range(1, 120) if here(person, d := day + timedelta(days=n))), None)


def away(person: dict[str, Any], first: date, count: int) -> dict[str, str | None]:
    if not person.get("stay"):
        return {}
    days = [first + timedelta(days=n) for n in range(count)]
    return {d.isoformat(): (b.isoformat() if (b := back(person, d)) else None) for d in days if not here(person, d)}


def away_now(person: dict[str, Any], now: datetime) -> dict[str, str | None]:
    """På byttedagen: ikke kommet ennå, eller dratt."""
    day = now.date()
    if not person.get("stay") or not here(person, day) or here_at(person, day, now.time()):
        return {}
    comes = not here(person, day - timedelta(days=1)) and now.time() < (_swap_time(person, day, True) or time(0))
    return {day.isoformat(): day.isoformat() if comes else b.isoformat() if (b := back(person, day)) else None}


def gone(people: list[dict[str, Any]], ids: list[str], day: date, at: time) -> bool:
    """Gjelder det bare barn som ikke er her da?"""
    mine = [p for p in people if p["id"] in ids]
    return bool(mine) and not any(here_at(p, day, at) for p in mine)


def periods(person: dict[str, Any], today: date, count: int = 4) -> list[dict[str, str]]:
    """De neste gangene barnet er her, til å se over."""
    out: list[dict[str, str]] = []
    start: date | None = None
    for n in range(-15, 200):
        d = today + timedelta(days=n)
        if here(person, d):
            start = start or d
        elif start:
            if d > today:
                out.append({"first": start.isoformat(), "last": (d - timedelta(days=1)).isoformat()})
            start = None
        if len(out) == count:
            break
    return out


def two_odd(person: dict[str, Any], today: date) -> bool:
    """Noen år har 53 uker. Da følger to oddetallsuker etter hverandre."""
    plan = (person.get("stay") or {}).get("plan")
    return bool(plan) and any((today + timedelta(days=n)).isocalendar().week == 53 for n in range(-6, 60))


def _days(value: Any, allowed: range) -> list[int]:
    return sorted({d for d in value if isinstance(d, int) and d in allowed}) if isinstance(value, list) else []


def read(body: dict[str, Any], old: dict[str, Any] | None) -> dict[str, Any] | None:
    """Opplegget foreldrene valgte. Uten plan og uten unntak bor barnet her hele tiden."""
    plan, kind = None, body.get("kind")
    if kind in ("uker", "helger"):
        weekend = kind == "helger"
        day = body.get("day")
        if day not in ((3, 4, 5) if weekend else range(7)):
            raise EngineError("ugyldig_dag", "Velg hvilken dag dere bytter.")
        at = str(body.get("at") or "skole")
        if at != "skole" and not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", at):
            raise EngineError("ugyldig_tid", "Velg et klokkeslett.")
        plan = {"kind": kind, "even": bool(body.get("even")), "day": day, "at": at}
        if weekend:
            plan |= {"until": 7 if body.get("until") == 7 else 6, "extra": _days(body.get("extra"), range(4))}
    swaps = (old or {}).get("swaps") or []
    return {"plan": plan, "swaps": swaps} if plan or swaps else None


def add_swap(stay: dict[str, Any] | None, body: dict[str, Any], today: date) -> dict[str, Any]:
    try:
        first, last = (date.fromisoformat(str(body.get(k))) for k in ("first", "last"))
    except ValueError as err:
        raise EngineError("ugyldig_dag", "Velg en dag.") from err
    if last < first or last < today or (last - first).days > 120:
        raise EngineError("ugyldig_dag", "Sjekk dagene.")
    swaps = [s for s in (stay or {}).get("swaps") or [] if s["last"] >= (today - WEEK).isoformat()]
    if len(swaps) >= MAX_SWAPS:
        raise EngineError("fullt", "Det er for mange unntak. Ta bort noen først.")
    swaps.append({"id": secrets.token_hex(4), "first": first.isoformat(), "last": last.isoformat(), "here": bool(body.get("here"))})
    return {"plan": (stay or {}).get("plan"), "swaps": swaps}


def drop_swap(stay: dict[str, Any] | None, ident: Any) -> dict[str, Any] | None:
    swaps = [s for s in (stay or {}).get("swaps") or [] if s["id"] != ident]
    plan = (stay or {}).get("plan")
    return {"plan": plan, "swaps": swaps} if plan or swaps else None
