"""Adresseforslag mens man skriver, og hvor lang tid turen tar. Ren Python, uten Home Assistant.

Adresser: Entur i Norge og Transitous ellers, de samme som finner holdeplassene. Reisetid: rutetjenesten til OpenStreetMap, drevet av FOSSGIS.
Bare omtrentlig sted sendes med søket, og svarene huskes, så det samme ikke spørres om to ganger.
"""
from __future__ import annotations

import math
import re
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import quote

from .board import clean
from .engine import EngineError
from .transport import ENTUR, _mode

MODES = {"bil": "routed-car", "sykkel": "routed-bike", "gange": "routed-foot"}
MAX_PLACES = 200
MARGIN = 5  # litt ekstra, til sko og parkering
CREDIT = "Reisetid fra OpenStreetMap og FOSSGIS, uten kø"
HOW = {"bil": "med bil", "sykkel": "på sykkel", "gange": "til fots"}
MAPS = ("egen", "google", "waze")
THERE = 300  # meter: da er man fremme
TRIP = """query($a:Float!,$b:Float!,$c:Float!,$d:Float!,$t:DateTime!,$x:Boolean!){trip(from:{coordinates:{latitude:$a,longitude:$b}},to:{coordinates:{latitude:$c,longitude:$d}},
dateTime:$t,arriveBy:$x,numTripPatterns:5){tripPatterns{expectedStartTime expectedEndTime legs{mode expectedStartTime line{publicCode} fromPlace{name}}}}}"""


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


def fits(text: str, hit: dict[str, Any]) -> bool:
    """Er treffet stedet som står i avtalen? «Hos Ella» og «Rom 204» skal ikke bli en tilfeldig gate."""
    ask, name, full = (set(re.findall(r"\w+", str(x).casefold())) for x in (text, hit["name"], hit["text"]))
    return bool(ask) and (ask <= full or bool(name) and name <= ask)


def route(mode: str, home: tuple[float, float], to: dict[str, Any], via: tuple[float, float] | None = None) -> tuple[str, str, dict[str, Any]]:
    """Der man drar fra, rundes av til rundt hundre meter. Skal man innom et sted på veien, som hjemme for å hente barna, er det med."""
    points = ";".join([f"{lon:.3f},{lat:.3f}" for lat, lon in (home, *([via] if via else []))] + [f"{to['lon']},{to['lat']}"])
    return "GET", f"https://routing.openstreetmap.de/{MODES[mode]}/route/v1/driving/{points}", {"params": {"overview": "false"}}


def read_route(data: Any) -> dict[str, float]:
    routes = (data or {}).get("routes") if isinstance(data, dict) else None
    if not routes or not isinstance(routes[0].get("duration"), (int, float)):
        raise EngineError("ingen_vei", "Fant ingen vei dit.")
    return {"min": max(1, math.ceil(routes[0]["duration"] / 60)), "km": round(routes[0].get("distance", 0) / 1000, 1)}


def leave_before(minutes: int) -> int:
    """Hvor lenge før man bør gå: reisetiden og litt til, rundet opp til nærmeste fem."""
    return min(240, math.ceil((minutes + MARGIN) / 5) * 5)


# ---------- buss, trikk, bane, tog og båt ----------
def transit(source: str, start: tuple[float, float], to: dict[str, Any], at: datetime, arrive: bool = True) -> tuple[str, str, dict[str, Any]]:
    """Reisen dit, enten framme til et klokkeslett eller fra et klokkeslett."""
    lat, lon = (round(x, 3) for x in start)
    if source == ENTUR:
        return "POST", "https://api.entur.io/journey-planner/v3/graphql", {"json": {"query": TRIP, "variables": {"a": lat, "b": lon, "c": to["lat"], "d": to["lon"], "t": at.isoformat(), "x": arrive}}}
    return "GET", "https://api.transitous.org/api/v5/plan", {"params": {"fromPlace": f"{lat},{lon}", "toPlace": f"{to['lat']},{to['lon']}", "time": at.isoformat(), "arriveBy": "true" if arrive else "false", "numItineraries": "5"}}


def read_transit(source: str, data: Any, at: datetime, arrive: bool = True) -> dict[str, Any]:
    """Den siste reisen som rekker det, eller den som er først framme."""
    trips: list[tuple[datetime, datetime, list[dict[str, str]]]] = []
    if source == ENTUR:
        for t in (((data or {}).get("data") or {}).get("trip") or {}).get("tripPatterns") or []:
            legs = [{"mode": _mode(x.get("mode")), "line": clean((x.get("line") or {}).get("publicCode"), 12), "from": clean((x.get("fromPlace") or {}).get("name"), 60), "at": x["expectedStartTime"]} for x in t.get("legs") or [] if x.get("mode") != "foot"]
            trips.append((datetime.fromisoformat(t["expectedStartTime"]), datetime.fromisoformat(t["expectedEndTime"]), legs))
    else:
        for t in (data or {}).get("itineraries") or []:
            legs = [{"mode": _mode(x.get("mode")), "line": clean(x.get("displayName") or x.get("routeShortName"), 12), "from": clean((x.get("from") or {}).get("name"), 60), "at": x["startTime"]} for x in t.get("legs") or [] if x.get("mode") != "WALK"]
            trips.append((datetime.fromisoformat(t["startTime"]), datetime.fromisoformat(t["endTime"]), legs))
    trips = [t for t in trips if t[2] and (t[1] <= at if arrive else t[0] >= at - timedelta(minutes=1))]
    if not trips:
        raise EngineError("ingen_reise", "Fant ingen buss eller bane som passer.")
    leave, there, legs = max(trips, key=lambda t: (t[0], -t[1].timestamp())) if arrive else min(trips, key=lambda t: (t[1], -t[0].timestamp()))
    zone = at.tzinfo
    return {"leave": leave.astimezone(zone).isoformat(), "arrive": there.astimezone(zone).isoformat(), "min": max(1, math.ceil((there - leave).total_seconds() / 60)),
            "legs": [{**x, "at": datetime.fromisoformat(x["at"]).astimezone(zone).isoformat()} for x in legs[:4]]}


def before_start(leave: str, start: datetime) -> int:
    """Hvor lenge før avtalen man må gå for å rekke bussen, rundet opp til nærmeste fem."""
    return min(240, max(5, math.ceil((start - datetime.fromisoformat(leave)).total_seconds() / 300) * 5))


# ---------- der telefonen er ----------
def meters(a: tuple[float, float], b: tuple[float, float]) -> float:
    dy, dx = math.radians(b[0] - a[0]), math.radians(b[1] - a[1]) * math.cos(math.radians((a[0] + b[0]) / 2))
    return 6_371_000 * math.hypot(dx, dy)


def directions(maps: str, system: str, version: Any, place: str, spot: dict[str, Any] | None, mode: str) -> dict[str, str]:
    """Knappen som åpner veibeskrivelsen. Uten et bestemt kart brukes det telefonen selv har."""
    there = f"{spot['lat']},{spot['lon']}" if spot and "lat" in spot else place
    to = quote(there, safe="")
    if maps == "waze":
        uri = f"https://waze.com/ul?ll={to}&navigate=yes" if there != place else f"https://waze.com/ul?q={to}&navigate=yes"
    elif maps == "google" or system not in ("ios", "android"):
        uri = f"https://www.google.com/maps/dir/?api=1&destination={to}&travelmode={({'sykkel': 'bicycling', 'gange': 'walking', 'buss': 'transit'}).get(mode, 'driving')}"
    elif system == "android":
        uri = f"deep-link://geo:0,0?q={quote(place if there == place else f'{there}({place})', safe='')}"  # telefonen spør, eller åpner det kartet som er valgt der
    else:
        number = tuple(int(x) for x in re.findall(r"\d+", str(version or ""))[:2])
        uri = f"https://maps.apple.com/directions?destination={to}&mode={({'sykkel': 'cycling', 'gange': 'walking', 'buss': 'transit'}).get(mode, 'driving')}" if number >= (18, 4) else \
            f"https://maps.apple.com/?daddr={to}&dirflg={({'gange': 'w', 'buss': 'r'}).get(mode, 'd')}"
    return {"action": "URI" if system == "android" else "FO_KART", "title": "Veibeskrivelse", "uri": uri}


def words(legs: list[dict[str, str]]) -> list[str]:
    """«Buss 3 kl. 13:36 fra Torget.»"""
    names = {"buss": "Buss", "trikk": "Trikk", "bane": "Bane", "tog": "Tog", "bat": "Båt", "fly": "Fly"}
    return [f"{names.get(x['mode'], 'Buss')} {x['line']} kl. {x['at'][11:16]} fra {x['from']}.".replace("  ", " ") for x in legs]
