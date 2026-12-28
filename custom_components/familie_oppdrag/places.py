"""Adresseforslag mens man skriver, og hvor lang tid turen tar. Ren Python, uten Home Assistant.

Adresser: Entur i Norge og Transitous ellers, de samme som finner holdeplassene. Reisetid: rutetjenesten til OpenStreetMap, drevet av FOSSGIS.
Bare omtrentlig sted sendes med søket, og svarene huskes, så det samme ikke spørres om to ganger.
"""
from __future__ import annotations

import math
import re
from typing import Any

from .board import clean
from .engine import EngineError
from .transport import ENTUR

MODES = {"bil": "routed-car", "sykkel": "routed-bike", "gange": "routed-foot"}
MAX_PLACES = 200
MARGIN = 5  # litt ekstra, til sko og parkering
CREDIT = "Reisetid fra OpenStreetMap og FOSSGIS, uten kø"


def turned(text: str) -> str:
    """«36 Nyvei» blir «Nyvei 36», så begge måter å skrive på gir samme forslag."""
    m = re.fullmatch(r"(\d{1,4}[a-zA-Z]?)\s+(\D.*)", text)
    return f"{m[2].strip()} {m[1]}" if m else text


def search(source: str, text: Any, lat: float | None, lon: float | None) -> tuple[str, str, dict[str, Any]]:
    text = turned(clean(text, 100))
    if len(text) < 3:
        raise EngineError("for_kort", "Skriv litt mer.")
    near = lat is not None and lon is not None and (lat, lon) != (0, 0)
    if source == ENTUR:
        return "GET", "https://api.entur.io/geocoder/v3/autocomplete", {"params": {"q": text, "limit": "12", **({"lat": f"{lat:.1f}", "lon": f"{lon:.1f}"} if near else {})}}
    return "GET", "https://api.transitous.org/api/v1/geocode", {"params": {"text": text, **({"place": f"{lat:.1f},{lon:.1f}", "placeBias": "2"} if near else {})}}


def _item(name: Any, town: Any, code: Any, lat: Any, lon: Any, street: bool) -> dict[str, Any] | None:
    name, town, code = clean(name, 80), clean(town, 60), clean(code, 12)
    if not name or not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
        return None
    where = " ".join(x for x in (code, town) if x)
    return {"text": f"{name}, {where}" if where and where != name else name, "name": name, "where": where, "street": street, "lat": round(float(lat), 5), "lon": round(float(lon), 5)}


def read_search(source: str, data: Any) -> list[dict[str, Any]]:
    """Forslagene. En gate uten nummer merkes, så man kan skrive videre."""
    out: list[dict[str, Any] | None] = []
    if source == ENTUR:
        for f in (data or {}).get("features") or []:
            p, at = f.get("properties") or {}, (f.get("geometry") or {}).get("coordinates") or [None, None]
            a = p.get("address") or {}
            if p.get("layer") in ("address", "poi") and len(at) == 2:
                out.append(_item((p.get("names") or {}).get("default"), a.get("locality"), a.get("postalCode"), at[1], at[0], p["layer"] == "address" and not a.get("houseNumber")))
    else:
        for p in data or []:
            if p.get("type") in ("ADDRESS", "PLACE"):
                area = next((x.get("name") for x in p.get("areas") or [] if x.get("default")), "")
                out.append(_item(p.get("name"), area, p.get("zip"), p.get("lat"), p.get("lon"), False))
    seen: dict[str, dict[str, Any]] = {}
    for x in out:
        if x:
            seen.setdefault(x["text"].casefold(), x)
    return list(seen.values())[:6]


def key(place: Any) -> str:
    return clean(place, 250).casefold()


def route(mode: str, home: tuple[float, float], to: dict[str, Any]) -> tuple[str, str, dict[str, Any]]:
    """Hjemmet rundes av til rundt hundre meter."""
    return "GET", f"https://routing.openstreetmap.de/{MODES[mode]}/route/v1/driving/{home[1]:.3f},{home[0]:.3f};{to['lon']},{to['lat']}", {"params": {"overview": "false"}}


def read_route(data: Any) -> dict[str, float]:
    routes = (data or {}).get("routes") if isinstance(data, dict) else None
    if not routes or not isinstance(routes[0].get("duration"), (int, float)):
        raise EngineError("ingen_vei", "Fant ingen vei dit.")
    return {"min": max(1, math.ceil(routes[0]["duration"] / 60)), "km": round(routes[0].get("distance", 0) / 1000, 1)}


def leave_before(minutes: int) -> int:
    """Hvor lenge før man bør gå: reisetiden og litt til, rundet opp til nærmeste fem."""
    return min(240, math.ceil((minutes + MARGIN) / 5) * 5)
