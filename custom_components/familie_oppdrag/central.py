"""Hjemmesentral: dashbordet for voksne. Rommene kommer fra rooms.py. Her avgjøres hva som er med, og hvorfor.

Ren kode uten Home Assistant. Familien kan la tavla fylle ut selv, eller velge alt selv.
Fyller tavla ut selv, skal bare det som hører hjemme i et rom bli med. Resten står i lista med en grunn, og kan slås på.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any

from . import rooms
from .engine import EngineError

SETTINGS: dict[str, Any] = {"on": False, "mode": None, "pin": False, "camera": False, "chooser": "delt", "hidden": [], "shown": [], "rooms_off": [], "order": [], "pages_off": [], "corner": "avtaler", "power": None, "energy": None}
MODES, CHOOSERS, CORNERS = ("auto", "egen"), ("delt", "eget"), ("avtaler", "kamera")
PAGES = ("sikkerhet", "kamera", "vaer", "strom", "musikk", "kalender")
DOMAINS = ("light", "switch", "climate", "media_player", "lock", "cover", "binary_sensor", "sensor", "camera")
KINDS = ("lys", "varme", "musikk", "dorer", "maaling", "bevegelse", "varsler", "kamera", "bryter")
SIGNAL = re.compile(r"indikator|indicator|status ?-?(led|lys|light)|\bled ring\b|backlight|baklys|bakgrunnslys", re.IGNORECASE)
MEASURES = {"temperature": "temp", "humidity": "fukt", "carbon_dioxide": "co2"}
EVENTS, LOW = 8, 15


def _kind(e: dict[str, Any]) -> str | None:
    c = (e.get("attributes") or {}).get("device_class")
    if e["domain"] == "sensor":
        return "maaling" if c in MEASURES else None
    if e["domain"] == "binary_sensor":
        return "dorer" if c in rooms.OPENINGS else "bevegelse" if c in rooms.MOTION else "varsler" if c in rooms.ALARMS else None
    return {"light": "lys", "climate": "varme", "media_player": "musikk", "lock": "dorer", "cover": "dorer", "camera": "kamera", "switch": "bryter"}.get(e["domain"])


def judge(areas: list[dict[str, Any]], entities: list[dict[str, Any]], live: bool = True) -> list[dict[str, Any]]:
    """Alt som kan være med, og om tavla ville tatt det med selv. live: det som mister kontakten en stund, forsvinner ikke."""
    out, here = [], {e["id"] for e in entities}
    has = {(a["id"], k) for a in areas for k, v in (("temp", a.get("temperature")), ("fukt", a.get("humidity"))) if rooms._number(v) is not None}
    damp = {e.get("device") for e in entities if e.get("device") and (e.get("attributes") or {}).get("device_class") == "humidity"}
    # En sensor som måler både temperatur og fukt, er nesten alltid laget for lufta i rommet
    order = sorted(entities, key=lambda e: 0 if e.get("device") in damp else 1)
    heard: set[tuple[Any, str]] = set()
    for e in order:
        a, kind, why = e.get("attributes") or {}, _kind(e), ""
        if kind is None:
            continue
        members = a.get("entity_id")
        if not live and e["state"] in rooms.GONE:
            why = "Uten kontakt nå"
        elif kind == "bryter":
            why = "Bryter. Ta den med hvis den styrer noe dere bruker."
        elif kind == "lys" and SIGNAL.search(e["name"]):
            why = "Signallys på en enhet"
        elif kind == "lys" and isinstance(members, (list, tuple)) and members and all(m in here for m in members):
            why = "Lysene i gruppa er med hver for seg"
        elif kind == "musikk" and a.get("device_class") == "tv":
            why = "TV"
        elif kind == "musikk":
            key = (e["area"], e["name"].casefold())
            why = "Samme høyttaler er med fra før" if key in heard and not live else ""
            heard.add(key)
        elif kind == "maaling":
            what = MEASURES[a["device_class"]]
            if what != "co2" and rooms.NOT_AIR.search(e["name"]):
                why = "Måler ikke lufta i rommet"
            elif rooms._number(e["state"]) is None:
                why = "Uten kontakt nå"
            elif (e["area"], what) in has:
                why = "Rommet har en slik måling fra før"
            else:
                has.add((e["area"], what))
        out.append({"id": e["id"], "area": e["area"], "name": e["name"], "kind": kind, "take": not why, "why": why})
    return sorted(out, key=lambda x: (KINDS.index(x["kind"]), x["name"].casefold()))


def chosen(areas: list[dict[str, Any]], entities: list[dict[str, Any]], c: dict[str, Any]) -> set[str]:
    """Det som skal vises, etter det familien har valgt."""
    if c["mode"] == "egen":
        return set(c["shown"])
    return ({x["id"] for x in judge(areas, entities) if x["take"]} - set(c["hidden"])) | set(c["shown"])


def settings(old: dict[str, Any], body: dict[str, Any], areas: list[str], known: set[str]) -> dict[str, Any]:
    new = {**old, **{k: body[k] for k in SETTINGS if k in body}}
    if new["mode"] not in (None, *MODES) or new["chooser"] not in CHOOSERS or new["corner"] not in CORNERS or (new["on"] and not new["mode"]):
        raise EngineError("ugyldig", "Ugyldig forespørsel.")

    def ids(key: str) -> list[str]:  # noe som er borte en stund, mister ikke valget sitt
        return list(dict.fromkeys(i for i in new[key] if i in known or i in old[key]))[:2000]
    hidden, shown = ids("hidden"), ids("shown")
    return {"on": bool(new["on"]), "mode": new["mode"], "pin": bool(new["pin"]), "camera": bool(new["camera"]), "chooser": new["chooser"], "corner": new["corner"], "hidden": [i for i in hidden if i not in shown], "shown": shown,
            "rooms_off": [a for a in new["rooms_off"] if a in areas], "order": [a for a in new["order"] if a in areas or a == rooms.UTE], "pages_off": [p for p in new["pages_off"] if p in PAGES],
            **{k: None if new[k] is None else str(new[k])[:255] if new[k] in known or new[k] == old[k] else "" for k in ("power", "energy")}}


def view(areas: list[dict[str, Any]], entities: list[dict[str, Any]], c: dict[str, Any], limits: dict[str, Any]) -> dict[str, Any]:
    want = chosen(areas, entities, c)
    left = [e for e in entities if e["id"] in want]
    if c["mode"] == "egen":  # målingen for området er bare med når rommet har noe annet, eller målingen selv er valgt
        used = {e["area"] for e in left}
        areas = [a for a in areas if a["id"] in used]
    join = {a: b for a, b in limits["join"].items() if a not in c["rooms_off"] and b not in c["rooms_off"]}
    out = rooms.build(areas, left, {**limits, "hidden": c["rooms_off"], "join": join, "switches": [e["id"] for e in left if e["domain"] == "switch"], "tv": c["shown"]}, more=True)
    place = {a: n for n, a in enumerate(c["order"])}
    out["rooms"].sort(key=lambda r: place.get(r["id"], len(place)))
    return out


def events(entities: list[dict[str, Any]], names: dict[str, str], now: datetime, started: datetime) -> list[dict[str, Any]]:
    """Det siste som skjedde med dører, låser og porter. Rett etter en omstart ser alt nytt ut, så det telles ikke."""
    out = []
    for e in entities:
        at, x = e.get("changed"), rooms._door(e, e.get("attributes") or {}) if e["domain"] in ("lock", "cover", "binary_sensor") else None
        if x is None or x["kind"] == "gardin" or x["state"] in ("ukjent",) or e["state"] in ("unknown", *rooms.GONE) or not at or at < started + timedelta(minutes=2) or now - at > timedelta(days=2):
            continue
        out.append({"id": e["id"], "name": rooms.short(e["name"], names.get(e["area"], "")), "room": names.get(e["area"], ""), "kind": x["kind"], "state": x["state"], "at": at.isoformat()})
    return sorted(out, key=lambda x: x["at"], reverse=True)[:EVENTS]


def low_batteries(entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Én linje for hver enhet, laveste først."""
    best: dict[str, dict[str, Any]] = {}
    for e in entities:
        if (e.get("attributes") or {}).get("device_class") != "battery":
            continue
        n = rooms._number(e["state"]) if e["domain"] == "sensor" else 0 if e["state"] == "on" else None
        if n is None or n > LOW:
            continue
        name = re.sub(r"[\s:-]*(batterinivå|batteri|battery level|battery)$", "", e["name"], flags=re.IGNORECASE) or e["name"]
        best.setdefault(e.get("device") or e["id"], {"name": name, "pct": round(n) if e["domain"] == "sensor" else None})
    return sorted(best.values(), key=lambda x: x["pct"] or 0)


def bars(points: list[tuple[datetime, float]], now: datetime) -> list[int | None]:
    """Snittet for hvert kvarter de siste tolv timene, eldste først."""
    box: list[list[float]] = [[] for _ in range(48)]
    for at, watt in points:
        n = 47 - int((now - at).total_seconds() // 900)
        if 0 <= n < 48:
            box[n].append(watt)
    return [round(sum(x) / len(x)) if x else None for x in box]


def plan(view_: dict[str, Any], body: dict[str, Any], adult: bool = False) -> list[tuple[str, str, dict[str, Any], list[str]]]:
    if body.get("do") == "god_natt":  # slår av lys og musikk. Dører og varme røres ikke
        playing = [x["id"] for r in view_["rooms"] for x in r["media"] if x["ok"] and x["state"] == "spiller" and x["play"]]
        return [*rooms.plan(view_, {"do": "alt_av"}), *([("media_player", "media_pause", {}, playing)] if playing else [])]
    return rooms.plan(view_, body, adult)
