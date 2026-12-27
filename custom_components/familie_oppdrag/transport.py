"""Avganger for buss, trikk, bane, tog og båt. Ren Python, uten Home Assistant.

Norge: Entur, som har all kollektivtrafikk i landet. Andre land: Transitous, en åpen og ikke-kommersiell tjeneste.
Her lages spørringene og leses svarene. Selve hentingen gjør hub.py.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from .board import clean
from .engine import EngineError

ENTUR, TRANSITOUS = "entur", "transitous"
HOME = "https://github.com/chrisdrag87/familie-oppdrag"
# Begge tjenestene krever at vi sier hvem vi er
HEADERS = {ENTUR: {"ET-Client-Name": "chrisdrag87-familieoppdrag"}, TRANSITOUS: {"User-Agent": f"familie-oppdrag (+{HOME})"}}
SECONDS = {ENTUR: 60, TRANSITOUS: 120}
CREDIT = {ENTUR: "Avganger fra Entur", TRANSITOUS: "Avganger fra Transitous, transitous.org/sources. Holdeplasser © OpenStreetMap"}
MODES = {"bus": "buss", "coach": "buss", "tram": "trikk", "metro": "bane", "rail": "tog", "water": "bat", "funicular": "bane", "trolleybus": "buss", "air": "fly",
         "subway": "bane", "ferry": "bat", "airplane": "fly", "cable_car": "bane", "odm": "buss", "ride_sharing": "buss"}
MAX_STOPS, MAX_ROUTES = 4, 40
QUERY = """query($id:String!,$n:Int!){stopPlace(id:$id){estimatedCalls(numberOfDepartures:$n,timeRange:86400,arrivalDeparture:departures){
realtime cancellation aimedDepartureTime expectedDepartureTime quay{publicCode} destinationDisplay{frontText}
serviceJourney{journeyPattern{directionType} line{id publicCode transportMode}}}}}"""


def source_for(country: str | None) -> str:
    return ENTUR if (country or "NO").upper() == "NO" else TRANSITOUS


def _mode(value: Any) -> str:
    v = str(value or "").lower()
    return MODES.get(v) or ("tog" if "rail" in v or v == "suburban" else "buss")


def search(source: str, text: Any, lat: float | None, lon: float | None) -> tuple[str, str, dict[str, Any]]:
    """Søk etter en holdeplass. Bare omtrentlig sted (rundt ti kilometer) sendes med, så nære treff kommer først."""
    text = clean(text, 60)
    if len(text) < 2:
        raise EngineError("mangler_navn", "Skriv navnet på holdeplassen.")
    near = lat is not None and lon is not None and (lat, lon) != (0, 0)
    if source == ENTUR:
        return "GET", "https://api.entur.io/geocoder/v3/autocomplete", {"params": {
            "q": text, "limit": "8", "layers": "stopPlace", **({"lat": f"{lat:.1f}", "lon": f"{lon:.1f}"} if near else {})}}
    return "GET", "https://api.transitous.org/api/v1/geocode", {"params": {"text": text, "type": "STOP", **({"place": f"{lat:.1f},{lon:.1f}", "placeBias": "2"} if near else {})}}


def read_search(source: str, data: Any) -> list[dict[str, Any]]:
    out = []
    if source == ENTUR:
        for f in (data or {}).get("features") or []:
            p = f.get("properties") or {}
            if p.get("layer") == "stopPlace" and str(p.get("id", "")).startswith("NSR:StopPlace:"):
                names = p.get("names") or {}
                out.append({"id": p["id"], "name": clean(names.get("default")), "place": clean((p.get("address") or {}).get("locality")),
                            "modes": list(dict.fromkeys(_mode(m.get("mode")) for m in p.get("transportModes") or []))})
    else:
        for p in data or []:
            if p.get("type") == "STOP" and p.get("id"):
                area = next((a.get("name") for a in p.get("areas") or [] if a.get("default")), "")
                out.append({"id": str(p["id"])[:200], "name": clean(p.get("name")), "place": clean(area), "modes": list(dict.fromkeys(_mode(m) for m in p.get("modes") or []))})
    return out[:8]


def departures(source: str, stop: str, count: int = 30) -> tuple[str, str, dict[str, Any]]:
    if source == ENTUR:
        return "POST", "https://api.entur.io/journey-planner/v3/graphql", {"json": {"query": QUERY, "variables": {"id": stop, "n": count}}}
    return "GET", "https://api.transitous.org/api/v5/stoptimes", {"params": {"stopId": stop, "n": str(count)}}


def _route(line: Any, code: str, direction: Any, to: str) -> str:
    """Linja og retningen. Uten kjent retning brukes stedet den kjører til."""
    return f"{line or code}|{direction if direction not in (None, '', 'unknown') else to}"


def read_departures(source: str, data: Any) -> list[dict[str, Any]]:
    out = []
    if source == ENTUR:
        place = ((data or {}).get("data") or {}).get("stopPlace")
        if place is None:
            raise EngineError("ukjent_holdeplass", "Fant ikke holdeplassen. Søk den opp på nytt.")
        for c in place.get("estimatedCalls") or []:
            journey = c.get("serviceJourney") or {}
            line, to = journey.get("line") or {}, clean((c.get("destinationDisplay") or {}).get("frontText"), 60)
            code = clean(line.get("publicCode"), 12)
            out.append({"route": _route(line.get("id"), code, (journey.get("journeyPattern") or {}).get("directionType"), to), "line": code, "to": to, "mode": _mode(line.get("transportMode")),
                        "at": c["expectedDepartureTime"], "plan": c["aimedDepartureTime"], "live": bool(c.get("realtime")), "off": bool(c.get("cancellation")),
                        "track": clean((c.get("quay") or {}).get("publicCode"), 6)})
    else:
        for c in (data or {}).get("stopTimes") or []:
            p, to = c.get("place") or {}, clean(c.get("headsign"), 60)
            at = p.get("departure") or p.get("scheduledDeparture")
            if not at:  # endestasjonen, der ingen går av gårde
                continue
            code = clean(c.get("displayName") or c.get("routeShortName"), 12)
            out.append({"route": _route(c.get("routeId"), code, c.get("directionId"), to), "line": code, "to": to, "mode": _mode(c.get("mode")), "at": at, "plan": p.get("scheduledDeparture") or at,
                        "live": bool(c.get("realTime")), "off": bool(c.get("cancelled") or c.get("tripCancelled") or p.get("cancelled")), "track": clean(p.get("track"), 6)})
    return sorted(out, key=lambda d: datetime.fromisoformat(d["at"]))


def routes(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Linjene som går herfra, med stedene de kjører til. Familien velger dem de bruker."""
    out: dict[str, dict[str, Any]] = {}
    for d in items:
        r = out.setdefault(d["route"], {"route": d["route"], "line": d["line"], "mode": d["mode"], "to": []})
        if d["to"] and d["to"] not in r["to"] and len(r["to"]) < 3:
            r["to"].append(d["to"])
    number = lambda r: (int("".join(c for c in r["line"] if c.isdigit()) or 9999), r["line"], r["to"])  # noqa: E731
    return sorted(out.values(), key=number)[:MAX_ROUTES]


def upcoming(stop: dict[str, Any], items: list[dict[str, Any]], now: datetime, limit: int = 8) -> list[dict[str, Any]]:
    """Avgangene familien rekker, når turen til holdeplassen er regnet med."""
    out = []
    for d in items:
        if stop["routes"] and d["route"] not in stop["routes"]:
            continue
        if (datetime.fromisoformat(d["at"]) - now).total_seconds() < stop["walk"] * 60 - 30:
            continue
        out.append({k: d[k] for k in ("line", "to", "mode", "at", "plan", "live", "off", "track")})
    return out[:limit]
