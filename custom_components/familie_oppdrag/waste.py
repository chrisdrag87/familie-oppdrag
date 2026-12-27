"""Tømmedager for avfall. Ren Python, uten Home Assistant.

Dagene kommer fra en kalender i Home Assistant, fra renovasjonen der familien bor, eller fra en plan familien legger inn selv.
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

from .board import as_day, clean
from .engine import EngineError

# Navnet på norsk, fargen på dunken og ordene som kjenner den igjen. Rekkefølgen teller: det mest bestemte først.
KINDS: dict[str, tuple[str, str, str]] = {
    "farlig": ("Farlig avfall", "#c62f2f", r"farlig|hazard|schadstoff|farligt|batter"),
    "hage": ("Hageavfall", "#8a6a3a", r"hage|garden|garten|yard|grün|gruen|trädgård|have(?=affald)|green waste|gft-tuin|snoei"),
    "tre": ("Juletre", "#2f7a48", r"juletre|christmas|weihnacht|tannenb|julgran|kerst"),
    "tekstil": ("Tekstiler", "#c0307a", r"tekstil|textil|textile|klær|clothes|kleider"),
    "glass": ("Glass og metall", "#1f8a8a", r"glass|glas|metal|blik"),
    "mat": ("Matavfall", "#5a9a34", r"mat(?=avfall|rest|\b)|\bmat|food|organic|\bbio|kompost|compost|madaffald|gft"),
    "papir": ("Papp og papir", "#2f7fd1", r"papir|papp|paper|papier|pappe|karton|cardboard|papper|pap\b"),
    "plast": ("Plastemballasje", "#8a4fc4", r"plast|plastic|gelb|yellow|pmd|wertstoff|recycl|resirk|gjenvinn|emballasje|verpack|packag"),
    "rest": ("Restavfall", "#454d55", r"rest|general|residual|refuse|rubbish|trash|garbage|household|hushåll|husholdning|black bin"),
    "annet": ("Annet", "#6d7680", r"(?!x)x"),
}
ORDER = ("rest", "mat", "papir", "plast", "glass", "hage", "farlig", "tekstil", "tre", "annet")  # slik de vises når familien velger
TRV = "https://trv.no/wp-json/wasteplan/v2/"  # Trondheim Renholdsverk
MAX_PLANS = 12


def kind_of(name: str) -> str:
    return next((k for k, (_, _, words) in KINDS.items() if re.search(words, name, re.IGNORECASE)), "annet")


def tidy(name: Any) -> str:
    """«Matavfall- OBS! NY APP» blir «Matavfall»."""
    text = re.split(r"\bOBS\b|\bNB\b\s*!|\(", str(name or ""), maxsplit=1)[0]
    return clean(text.strip(" -–,.:"), 40) or "Avfall"


def item(day: str, name: Any, colors: dict[str, str], kind: str | None = None) -> dict[str, str]:
    title = tidy(name)
    kind = kind if kind in KINDS else kind_of(title)
    return {"date": day, "name": title, "kind": kind, "color": colors.get(kind) or KINDS[kind][1]}


def trv_search(text: Any) -> tuple[str, str, dict[str, Any]]:
    text = clean(text, 60)
    if len(text) < 3:
        raise EngineError("mangler_adresse", "Skriv adressen, for eksempel Storgata 1.")
    return "GET", TRV + "adress", {"params": {"s": text}}


def read_trv_search(data: Any) -> list[dict[str, str]]:
    return [{"id": x["id"], "name": clean(x.get("adresse"))} for x in data or [] if isinstance(x, dict) and re.fullmatch(r"[0-9a-f-]{36}", str(x.get("id")))][:10]


def trv_plan(ident: str, today: date) -> tuple[str, str, dict[str, Any]]:
    if not re.fullmatch(r"[0-9a-f-]{36}", str(ident)):
        raise EngineError("ukjent_adresse", "Ukjent adresse.")
    return "GET", f"{TRV}calendar/{ident}", {"params": {"from": today.isoformat(), "to": (today + timedelta(days=90)).isoformat()}}


def read_trv_plan(data: Any) -> list[dict[str, str]]:
    out = {(as_day(str(x.get("dato"))[:10]), tidy(x.get("fraksjon"))) for x in (data or {}).get("calendar") or []}
    return [{"date": d, "name": n} for d, n in sorted(out)]


def read_plan(body: dict[str, Any]) -> dict[str, Any]:
    """En plan familien legger inn selv: hva som hentes, en dag det hentes, og hvor mange uker det er mellom."""
    kind = body.get("kind")
    if kind not in KINDS:
        raise EngineError("ukjent_avfall", "Velg hva som hentes.")
    try:
        weeks = int(body.get("weeks") or 1)
    except (TypeError, ValueError):
        weeks = 0
    if not 1 <= weeks <= 26:
        raise EngineError("ugyldig_plan", "Velg hvor ofte det hentes.")
    return {"kind": kind, "name": clean(body.get("name"), 40) or KINDS[kind][0], "first": as_day(body.get("first")), "weeks": weeks}


def expand(plans: list[dict[str, Any]], first: date, days: int) -> list[dict[str, str]]:
    out, last = [], first + timedelta(days=days)
    for p in plans:
        start, step = date.fromisoformat(p["first"]), p["weeks"] * 7
        day = start + timedelta(days=max(0, -(-(first - start).days // step)) * step)
        while day < last:
            out.append({"date": day.isoformat(), "name": p["name"], "kind": p["kind"]})
            day += timedelta(days=step)
    return out


def merge(items: list[dict[str, str]], first: date, days: int, colors: dict[str, str]) -> list[dict[str, str]]:
    """Alt som hentes i perioden, uten dobbelt når to kilder sier det samme."""
    low, high = first.isoformat(), (first + timedelta(days=days)).isoformat()
    seen: dict[tuple[str, str], dict[str, str]] = {}
    for x in items:
        if low <= x["date"] < high:
            y = item(x["date"], x["name"], colors, x.get("kind"))
            seen.setdefault((y["date"], y["name"].casefold() if y["kind"] == "annet" else y["kind"]), y)
    return sorted(seen.values(), key=lambda x: (x["date"], x["name"]))
