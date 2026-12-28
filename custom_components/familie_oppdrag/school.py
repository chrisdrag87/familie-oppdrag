"""Skolens ferier og fridager fra en kalenderfil (.ics). Ren Python, uten Home Assistant.

Grunnskolen følger ruta til kommunen, videregående følger fylket. Barnehager har egne dager. Planleggingsdager varierer mellom skolene og må ofte legges inn for hånd.
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

SOURCE = "https://www.skoleruta.com/ics/kommune-{}.ics"  # grunnskolen
SOURCE_COUNTY = "https://www.skoleruta.com/ics/fylke-{}.ics"  # videregående
FIRST, LAST = "første skoledag", "siste skoledag"


def slug(kommune: str) -> str:
    """«Østre Toten» blir ostre-toten, slik adressene hos kilden er."""
    name = re.sub(r"\s+kommune$", "", str(kommune).strip().lower())
    for a, b in (("æ", "ae"), ("ø", "o"), ("å", "a"), ("ö", "o"), ("ä", "a")):
        name = name.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")[:60]


def parse_ics(text: str) -> list[dict[str, Any]]:
    """Heldagsavtaler fra en .ics. Sluttdatoen i fila er dagen etter, her er den siste fridagen."""
    out: list[dict[str, Any]] = []
    now: dict[str, str] | None = None
    for line in re.sub(r"\r?\n[ \t]", "", text).splitlines():
        if line == "BEGIN:VEVENT":
            now = {}
        elif line == "END:VEVENT" and now is not None:
            if now.get("SUMMARY") and re.fullmatch(r"\d{8}", now.get("DTSTART", "")):
                first = date.fromisoformat(now["DTSTART"])
                end = now.get("DTEND", "")
                last = date.fromisoformat(end) - timedelta(days=1) if re.fullmatch(r"\d{8}", end) else first
                name = re.sub(r"\\(.)", r"\1", now["SUMMARY"]).strip()[:80]
                out.append({"name": name, "first": first.isoformat(), "last": max(first, last).isoformat()})
            now = None
        elif now is not None and ":" in line:
            key, value = line.split(":", 1)
            now.setdefault(key.split(";")[0].upper(), value.strip())
    return sorted(out, key=lambda e: (e["first"], e["last"]))


def free_periods(events: list[dict[str, Any]], today: date) -> list[dict[str, Any]]:
    """Dagene skolen er stengt, fra i dag og framover. Sommerferien regnes ut fra siste og første skoledag."""
    out = [dict(e) for e in events if e["name"].casefold() not in (FIRST, LAST)]
    starts = [date.fromisoformat(e["first"]) for e in events if e["name"].casefold() == FIRST]
    for e in events:
        if e["name"].casefold() == LAST:
            end = date.fromisoformat(e["first"])
            start = next((s for s in sorted(starts) if s > end), None)
            if start:
                out.append({"name": "Sommerferie", "first": (end + timedelta(days=1)).isoformat(), "last": (start - timedelta(days=1)).isoformat()})
    return sorted((e for e in out if e["last"] >= today.isoformat()), key=lambda e: e["first"])


# ---------- røde dager i Norge og Danmark, regnet ut uten nett. Store bededag er ikke helligdag i Danmark fra 2024 ----------
OWN = ("NO", "DK")


def easter(year: int) -> date:
    a, b, c = year % 19, year // 100, year % 100
    h = (19 * a + b - b // 4 - (8 * b + 13) // 25 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    n = h + k - 7 * ((a + 11 * h + 22 * k) // 451) + 114
    return date(year, n // 31, n % 31 + 1)


def public_holidays(year: int, country: str = "NO") -> dict[str, str]:
    e = easter(year)
    days = [(date(year, 1, 1), "Første nyttårsdag"), (e - timedelta(days=3), "Skjærtorsdag"), (e - timedelta(days=2), "Langfredag"), (e, "Første påskedag"), (e + timedelta(days=1), "Andre påskedag"),
            *(((date(year, 5, 1), "Første mai"), (date(year, 5, 17), "Grunnlovsdagen")) if country == "NO" else ()),
            (e + timedelta(days=39), "Kristi himmelfartsdag"), (e + timedelta(days=49), "Første pinsedag"), (e + timedelta(days=50), "Andre pinsedag"), (date(year, 12, 25), "Første juledag"), (date(year, 12, 26), "Andre juledag")]
    out: dict[str, str] = {}
    for d, name in days:
        out[d.isoformat()] = f"{out[d.isoformat()]} og {name.lower()}" if d.isoformat() in out else name  # Kristi himmelfartsdag kan falle på 1. eller 17. mai
    return out


def _nth(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def marked_days(year: int, country: str = "NO") -> dict[str, str]:
    """Dager familien venter på, men som ikke er røde. Skole og jobb går som vanlig."""
    e, sun = easter(year), 6
    advent = date(year, 12, 24) - timedelta(days=(date(year, 12, 24).weekday() - 6) % 7)  # fjerde søndag i advent
    eves = [(date(year, 12, 24), "Julaften"), (date(year, 12, 31), "Nyttårsaften")]
    if country in ("NO", "DK"):
        days = [*eves, (date(year, 2, 14), "Valentinsdagen"), (e - timedelta(days=49), "Fastelavn"), (_nth(year, 2, sun, 2) if country == "NO" else _nth(year, 5, sun, 2), "Morsdag"),
                (_nth(year, 11, sun, 2) if country == "NO" else date(year, 6, 5), "Farsdag"), (date(year, 6, 23), "Sankthansaften"), (date(year, 10, 31), "Halloween"), (date(year, 12, 13), "Luciadagen"), (date(year, 12, 23), "Lille julaften"),
                *((advent - timedelta(days=7 * (4 - n)), f"{n}. søndag i advent") for n in (1, 2, 3, 4)), *([(e - timedelta(days=1), "Påskeaften")] if country == "NO" else [(date(year, 11, 10), "Mortensaften")])]
    elif country in ("US", "CA", "GB", "IE", "AU", "NZ"):
        mother = e - timedelta(days=21) if country in ("GB", "IE") else _nth(year, 5, sun, 2)
        days = [*eves, (date(year, 2, 14), "Valentinsdagen"), (mother, "Morsdag"), (_nth(year, 9, sun, 1) if country in ("AU", "NZ") else _nth(year, 6, sun, 3), "Farsdag"), (date(year, 10, 31), "Halloween")]
    else:
        days = eves if country in OPEN or country in ("FI", "IS") else eves[1:]
    out: dict[str, str] = {}
    for d, name in days:
        out[d.isoformat()] = f"{out[d.isoformat()]} og {name[:1].lower() + name[1:]}" if d.isoformat() in out else name
    return out


# ---------- andre land: openholidaysapi.org, åpne data uten innlogging ----------
OPEN = ("AT", "BE", "BG", "BR", "BY", "CH", "CZ", "DE", "EE", "ES", "FR", "HR", "HU", "IE", "IT", "LI", "LT", "LU", "LV", "MC", "MD", "MT", "MX", "NL", "PL", "PT", "RO", "RS", "SE", "SI", "SK", "ZA")
API = "https://openholidaysapi.org/"


def _name(item: dict[str, Any]) -> str:
    names = item.get("name") or []
    return str(next((n["text"] for n in names if n.get("language") == "EN"), names[0]["text"] if names else ""))[:80]


def regions(country: str) -> tuple[str, str, dict[str, Any]]:
    return "GET", API + "Subdivisions", {"params": {"countryIsoCode": country, "languageIsoCode": "EN"}}


def read_regions(data: Any) -> list[dict[str, str]]:
    return sorted(({"id": x["code"], "name": _name(x)} for x in data or [] if re.fullmatch(r"[A-Z0-9-]{2,20}", str(x.get("code")))), key=lambda x: x["name"])


def holidays(country: str, region: Any, today: date, what: str = "SchoolHolidays") -> tuple[str, str, dict[str, Any]]:
    params = {"countryIsoCode": country, "languageIsoCode": "EN", "validFrom": today.isoformat(), "validTo": (today + timedelta(days=500)).isoformat()}
    if re.fullmatch(r"[A-Z0-9-]{2,20}", str(region or "")):
        params["subdivisionCode"] = str(region)
    return "GET", API + what, {"params": params}


def read_open(data: Any, today: date) -> list[dict[str, Any]]:
    out = {(_name(x) or "Holiday", str(x.get("startDate"))[:10], str(x.get("endDate"))[:10]) for x in data or []}
    return [{"name": n, "first": a, "last": b} for n, a, b in sorted(out, key=lambda x: x[1]) if b >= today.isoformat()][:60]


def read_public(data: Any, region: Any) -> dict[str, str]:
    """Røde dager som gjelder hele landet, eller regionen familien valgte."""
    return {str(x.get("startDate"))[:10]: _name(x) or "Holiday" for x in data or [] if x.get("nationwide") or region}


def period(item: dict[str, Any]) -> str:
    return f"{item.get('first')}/{item.get('last')}"
