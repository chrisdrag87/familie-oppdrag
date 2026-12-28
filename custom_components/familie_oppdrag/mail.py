"""Hvilke dager kommer posten? Ren Python, uten Home Assistant.

I Norge, Sverige og Finland slås dagene opp på postnummeret, i det samme oppslaget som ligger åpent på sidene til posten der.
Andre steder velger familien ukedagene selv. Er uka og neste uke ulike, veksler de.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

from .engine import EngineError

SERVICES = {"NO": "Posten", "SE": "PostNord", "FI": "Posti"}
URLS = {"NO": "https://www.posten.no/levering-av-post/_/service/no.posten.website/delivery-days", "SE": "https://portal.postnord.com/api/sendoutarrival/closest", "FI": "https://www.posti.fi/maildelivery-api-proxy/"}
FIELD = {"NO": "postalCode", "SE": "postalCode", "FI": "q"}
SWEDISH = ("januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december")
UNTIL = 18  # etter dette er dagens post kommet


def read_code(country: str, value: Any) -> str:
    code = re.sub(r"\D", "", str(value or ""))
    if len(code) != (4 if country == "NO" else 5):
        raise EngineError("ugyldig_postnummer", "Sjekk postnummeret.")
    return code


def request(country: str, code: str) -> tuple[str, str, dict[str, Any]]:
    return "GET", URLS[country], {"params": {FIELD[country]: code}}


def _day(value: Any) -> str | None:
    text = str(value or "").strip().casefold()
    try:
        return date.fromisoformat(text[:10]).isoformat()
    except ValueError:
        m = re.fullmatch(r"(\d{1,2}) (\w+),? (\d{4})", text)
        return date(int(m[3]), SWEDISH.index(m[2]) + 1, int(m[1])).isoformat() if m and m[2] in SWEDISH else None


def read(country: str, answer: Any) -> list[str]:
    """Dagene i svaret, tidligst først."""
    found: list[Any] = []
    if country == "NO" and isinstance(answer, dict):
        found = answer.get("delivery_dates") or []
    elif country == "SE" and isinstance(answer, dict):
        found = [answer.get("delivery"), answer.get("upcoming")]
    elif country == "FI" and isinstance(answer, list) and answer and isinstance(answer[0], dict):
        found = answer[0].get("deliveryDates") or []
    days = sorted({d for x in found if (d := _day(x))}) if isinstance(found, list) else []
    if not days:
        raise EngineError("ukjent_postnummer", "Fant ingen leveringsdager for det postnummeret.")
    return days


def read_plan(weeks: Any, today: date) -> dict[str, Any]:
    """Ukedagene denne uka og neste uke. Er de like, kommer posten på de samme dagene hver uke."""
    if not isinstance(weeks, list) or len(weeks) not in (1, 2) or not all(isinstance(w, list) and all(isinstance(d, int) and 0 <= d <= 6 for d in w) for w in weeks) or not any(weeks):
        raise EngineError("mangler_dager", "Velg minst én dag.")
    weeks = [sorted(set(w)) for w in weeks]
    return {"weeks": weeks[:1] if weeks[0] == weeks[-1] else weeks, "from": (today - timedelta(days=today.weekday())).isoformat()}


def turned(plan: dict[str, Any], today: date) -> list[list[int]]:
    """Planen sett fra denne uka."""
    n = ((today - timedelta(days=today.weekday())) - date.fromisoformat(plan["from"])).days // 7 % len(plan["weeks"])
    return plan["weeks"][n:] + plan["weeks"][:n]


def days(mail: dict[str, Any], first: date, count: int, red: Callable[[date], Any]) -> list[str]:
    """Dagene posten kommer i en periode. På røde dager kommer den ikke."""
    span = [first + timedelta(days=n) for n in range(count)]
    if plan := mail.get("plan"):
        return [d.isoformat() for d in span if d.weekday() in turned(plan, d)[0] and not red(d)]
    known = set(mail.get("days") or [])
    return [d.isoformat() for d in span if d.isoformat() in known]
