"""Styring: rommene lages av områdene i Home Assistant, og styringen av det som ligger i dem.

Ren kode uten Home Assistant, så alt kan prøves alene. hub.py leser registrene og kjører handlingene.
Tavla kan være åpen uten innlogging hjemme. Derfor kan den bare styre det den viser, og å låse opp eller åpne en port krever PIN.
"""
from __future__ import annotations

import re
from typing import Any

from .engine import EngineError

SETTINGS: dict[str, Any] = {"on": False, "back": 5, "hidden": [], "join": {}, "switches": [], "min": 15, "max": 28, "own": False, "dashboard": "", "dashboard_name": ""}
BACK = (0, 2, 5, 10, 30)
OUTSIDE = re.compile(r"^(ute|utendørs|uteområde|hage\w*|terrasse\w*|veranda\w*|balkong\w*|altan\w*|uteplass\w*|inngangsparti|utebod|gårdsplass\w*|have|udenfor|udendørs|indkørsel|outside|outdoors?|garden|back ?yard|front ?yard|patio|terrace|balcony|porch|driveway)$", re.IGNORECASE)
UTE = "ute"  # alt ute er ett rom
GONE = ("unavailable", None)  # «unknown» er noe annet: det kan styres, men sier ikke selv hvordan det står
GATES = ("garage", "gate", "door")
OPENINGS = {"door": "dor", "garage_door": "dor", "opening": "dor", "window": "vindu"}
MOTION, ALARMS = ("motion", "occupancy", "presence"), {"smoke": "royk", "gas": "gass", "carbon_monoxide": "gass", "moisture": "vann"}
NOT_AIR = re.compile(r"kjøleskap|køleskab|fryse|fridge|freezer|refrigerator|\b(cpu|gpu|soc|chip|nvme|ssd|disk)\b|prosessor|processor|vann|vand|water|gulv|floor|ovn\b|oven|steketerm|batteri|battery|enhet|enhed|device|intern", re.IGNORECASE)  # måler noe annet enn lufta i rommet
PAUSE, VOLUME, PREVIOUS, NEXT, PLAY = 1, 4, 16, 32, 16384
MAX = 24  # så mye av hver ting i ett rom


def _number(value: Any) -> float | None:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if n == n and abs(n) < 1e6 else None


def dashboards(panels: list[dict[str, Any]], overview: str) -> list[dict[str, Any]]:
    """Dashbordene familien kan vise i Styring, av sidene i Home Assistant. Oversikten har ikke noe eget navn."""
    own = [{"id": p["id"], "name": p["title"] or p["id"], "admin": p["admin"]} for p in panels if p["kind"] == "lovelace" and (p["title"] or p["id"] != "lovelace")]
    first = next((p for kind in ("home", "lovelace") for p in panels if p["kind"] == kind and p["id"] == kind and (kind == "home" or not p["title"])), None)
    return [*([{"id": first["id"], "name": overview, "admin": first["admin"]}] if first else []), *sorted(own, key=lambda x: x["name"].casefold())]


def dashboard(control: dict[str, Any], found: list[dict[str, Any]], ready: bool) -> dict[str, str] | None:
    """Dashbordet Styring viser, eller ingenting når den skal vise rommene. Mens Home Assistant starter, gjelder det som er valgt."""
    if not control["own"] or not control["dashboard"]:
        return None
    now = next((x for x in found if x["id"] == control["dashboard"]), None)
    if now is None and ready:
        return None
    return {"id": control["dashboard"], "name": now["name"] if now else control["dashboard_name"]}


def settings(old: dict[str, Any], body: dict[str, Any], areas: list[str], switches: list[str], found: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Valgene de voksne gjør under Foreldre. Bare områder, brytere og dashbord som finnes, tas med."""
    new = {**old, **{k: body[k] for k in SETTINGS if k in body and k != "dashboard_name"}}
    chosen, name = new.get("dashboard") or "", old.get("dashboard_name", "")
    if chosen != old.get("dashboard", ""):  # et som er slettet etterpå, står til noen velger et annet
        if (match := next((x for x in found or [] if x["id"] == chosen), None)) is None:
            raise EngineError("ugyldig", "Fant ikke dashbordet. Velg et annet.")
        name = match["name"]
    try:
        low, high, back = int(new["min"]), int(new["max"]), int(new["back"])
    except (TypeError, ValueError) as err:
        raise EngineError("ugyldig", "Ugyldig forespørsel.") from err
    if not 5 <= low < high <= 35 or back not in BACK:
        raise EngineError("ugyldig", "Ugyldig forespørsel.")
    join = {a: b for a, b in dict(new["join"]).items() if a in areas and b in areas and a != b}
    join = {a: b for a, b in join.items() if b not in join}  # ett ledd er nok
    return {"on": bool(new["on"]), "back": back, "hidden": [a for a in new["hidden"] if a in areas], "join": join, "switches": [s for s in new["switches"] if s in switches], "min": low, "max": high,
            "own": bool(new.get("own")), "dashboard": chosen, "dashboard_name": name}


def short(name: str, *rooms: str) -> str:
    """«Stue taklys» heter bare «Taklys» inne i stua."""
    for room in rooms:
        if not room:
            continue
        for new in (re.sub(rf"^{re.escape(room)}[\s:,-]+", "", name, flags=re.IGNORECASE), re.sub(rf"[\s:,(-]+{re.escape(room)}\)?$", "", name, flags=re.IGNORECASE)):
            if new != name and new.strip():
                new = new.strip()
                return new[:1].upper() + new[1:]
    return name


def _light(e: dict[str, Any], a: dict[str, Any]) -> dict[str, Any]:
    dim = any(m not in ("onoff", "unknown") for m in a.get("supported_color_modes") or [])
    on, level = e["state"] == "on", _number(a.get("brightness"))
    return {"on": on, "dim": dim, "pct": 0 if not on else max(1, round(level / 2.55)) if dim and level is not None else 100}


def _color(a: dict[str, Any]) -> dict[str, Any]:
    """Fargen på lyset, og hva lampa kan stilles til. Brukes bare av Hjemmesentral."""
    modes, rgb, out = a.get("supported_color_modes") or [], a.get("rgb_color"), {}
    low, high = _number(a.get("min_color_temp_kelvin")), _number(a.get("max_color_temp_kelvin"))
    if "color_temp" in modes and low and high and low < high:
        out["ct"] = [round(low), round(high), round(n) if (n := _number(a.get("color_temp_kelvin"))) else None]
    if any(m in ("hs", "rgb", "xy", "rgbw", "rgbww") for m in modes):
        out["rgb"] = True
    if isinstance(rgb, (list, tuple)) and len(rgb) == 3 and out:
        out["color"] = "#" + "".join(f"{max(0, min(255, int(n))):02x}" for n in rgb)
    return out


def _heat(e: dict[str, Any], a: dict[str, Any], limits: dict[str, Any]) -> dict[str, Any] | None:
    target = _number(a.get("temperature"))
    low, high = max(_number(a.get("min_temp")) or limits["min"], limits["min"]), min(_number(a.get("max_temp")) or limits["max"], limits["max"])
    off = e["state"] == "off"
    if target is None and _number(a.get("current_temperature")) is None:
        return None
    return {"target": None if off else target, "now": _number(a.get("current_temperature")), "min": low, "max": high, "step": 1 if (_number(a.get("target_temp_step")) or 0.5) >= 1 else 0.5,
            "doing": "av" if off else {"heating": "varmer", "cooling": "kjoler", "idle": "holder", "off": "holder"}.get(a.get("hvac_action"), "pa"), "set": not off and target is not None and low < high}


def _media(e: dict[str, Any], a: dict[str, Any]) -> dict[str, Any]:
    can, vol = int(_number(a.get("supported_features")) or 0), _number(a.get("volume_level"))
    active = e["state"] in ("playing", "paused", "buffering")
    return {"state": "spiller" if e["state"] in ("playing", "buffering") else "pause" if e["state"] == "paused" else "av", "title": str(a.get("media_title") or a.get("source") or "")[:120] if active else "",
            "artist": str(a.get("media_artist") or "")[:120] if active else "", "volume": None if vol is None or not can & VOLUME else round(vol * 100),
            "play": bool(can & (PAUSE | PLAY)), "next": bool(can & NEXT), "previous": bool(can & PREVIOUS)}


def _door(e: dict[str, Any], a: dict[str, Any]) -> dict[str, Any] | None:
    s, kind = e["state"], a.get("device_class")
    if e["domain"] == "lock":
        return {"kind": "las", "state": {"locked": "last", "locking": "last", "unlocked": "ulast", "unlocking": "ulast", "open": "ulast", "jammed": "feil"}.get(s, "ukjent")}
    if e["domain"] == "cover":
        return {"kind": "port" if kind in GATES else "gardin", "state": "lukket" if s in ("closed", "closing") else "apen" if s in ("open", "opening") else "ukjent"}
    return {"kind": OPENINGS[kind], "state": "apen" if s == "on" else "lukket"} if kind in OPENINGS else None


def build(areas: list[dict[str, Any]], entities: list[dict[str, Any]], chosen: dict[str, Any], more: bool = False, machines: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """areas: id, name, floor, level, temperature, humidity. entities: id, domain, area, name, state, attributes. Skjulte og tekniske ting er alt tatt bort."""
    rooms: dict[str, dict[str, Any]] = {}
    home: dict[str, str] = {}
    known = {x["id"]: x for x in areas}
    for x in areas:
        if x["id"] in chosen["hidden"]:
            continue
        main = known.get(chosen["join"].get(x["id"], x["id"]), x)
        if main["id"] in chosen["hidden"]:
            continue
        out = bool(OUTSIDE.match(main["name"]) or OUTSIDE.match(main.get("floor") or ""))
        ident = UTE if out else main["id"]
        home[x["id"]] = ident
        r = rooms.setdefault(ident, {"id": ident, "name": "Ute" if out else main["name"], "out": out, "floor": None if out else main.get("floor"), "level": main.get("level"), "names": [], "measure": [], "damp": [],
                                     "lights": [], "heat": [], "media": [], "doors": [], **({"motion": None, "co2": None, "alarms": []} if more else {})})
        r["names"].append(x["name"])
        first = x["id"] == main["id"]  # målingen i hovedrommet teller når to er slått sammen
        for key, value in (("measure", x.get("temperature")), ("damp", x.get("humidity"))):
            if (n := _number(value)) is not None:
                r[key].insert(0, n) if first else r[key].append(n)
    seen = {e["id"] for e in entities if home.get(e["area"] or "")}
    for e in entities:
        r, a, ok = rooms.get(home.get(e["area"] or "", "")), e.get("attributes") or {}, e["state"] not in GONE
        if r is None:
            continue
        if e["domain"] == "sensor":
            n, what = _number(e["state"]), a.get("device_class")
            if n is not None and what in ("temperature", "humidity") and not NOT_AIR.search(e["name"]):
                r["measure" if what == "temperature" else "damp"].append(n)
            elif n is not None and more and what == "carbon_dioxide" and r["co2"] is None:
                r["co2"] = round(n)
            continue
        base = {"id": e["id"], "name": short(e["name"], *r["names"]), "ok": ok}
        if e["domain"] == "light" or (e["domain"] == "switch" and e["id"] in chosen["switches"]):
            members = a.get("entity_id")
            if e["domain"] == "light" and isinstance(members, (list, tuple)) and members and all(m in seen for m in members):
                continue  # alle lysene i gruppa vises alt hver for seg
            r["lights"].append({**base, **(_light(e, a) if e["domain"] == "light" else {"on": e["state"] == "on", "dim": False, "pct": 100 if e["state"] == "on" else 0}), **(_color(a) if more else {})})
        elif e["domain"] == "climate" and (x := _heat(e, a, chosen)):
            r["heat"].append({**base, **x})
            if x["now"] is not None:
                r["measure"].append(x["now"])
        elif e["domain"] == "media_player" and ok and (a.get("device_class") != "tv" or e["id"] in chosen.get("tv", ())):
            r["media"].append({**base, **_media(e, a)})
        elif e["domain"] in ("lock", "cover", "binary_sensor") and (x := _door(e, a)):
            r["doors"].append({**base, **x})
        elif more and e["domain"] == "binary_sensor" and a.get("device_class") in MOTION:
            r["motion"] = bool(r["motion"]) or e["state"] == "on"
        elif more and e["domain"] == "binary_sensor" and a.get("device_class") in ALARMS:
            r["alarms"].append({**base, "kind": ALARMS[a["device_class"]], "on": e["state"] == "on"})
    for m in machines or []:  # det «Huset følger med» vet om vaskemaskinen og slikt
        if (r := rooms.get(home.get(m["area"] or "", ""))) is not None:
            r.setdefault("machines", []).append({k: v for k, v in m.items() if k != "area"})
    out = []
    for r in rooms.values():
        r["media"] = _speakers(r["media"])
        for key in ("lights", "heat", "media", "doors"):
            r[key] = sorted(r[key], key=lambda x: x["name"].casefold())[:MAX]
        r["temp"], r["hum"] = (r.pop("measure") or [None])[0], (r.pop("damp") or [None])[0]
        lit = [x for x in r["lights"] if x["on"] and x["ok"]]
        r["on"], r["pct"] = len(lit), round(sum(x["pct"] for x in lit) / len(lit)) if lit else 0
        r.pop("names")
        if r["temp"] is not None or any(r[k] for k in ("lights", "heat", "media", "doors")) or r.get("machines") or (more and (r["alarms"] or r["co2"] is not None)):
            out.append(r)
    out.sort(key=lambda r: (r["out"], -(r["level"] if r["level"] is not None else 0)))  # ellers i samme rekkefølge som i Home Assistant
    floors = {r["floor"] for r in out if not r["out"]}
    inside = [r["temp"] for r in out if not r["out"] and r["temp"] is not None]
    return {"rooms": out, "floors": None not in floors and len(floors) > 1, "on": sum(r["on"] for r in out), "temp": round(sum(inside) / len(inside), 1) if inside else None}


def _speakers(found: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Samme høyttaler kan ligge i flere integrasjoner. Den som spiller, er den som gjelder."""
    best: dict[str, dict[str, Any]] = {}
    rank = {"spiller": 2, "pause": 1, "av": 0}
    for x in found:
        old = best.get(x["name"].casefold())
        if old is None or rank[x["state"]] > rank[old["state"]]:
            best[x["name"].casefold()] = x
    return list(best.values())


def plan(view: dict[str, Any], body: dict[str, Any], adult: bool = False) -> list[tuple[str, str, dict[str, Any], list[str]]]:
    """Gjør et trykk om til handlinger i Home Assistant: domene, tjeneste, data og entiteter. Bare det tavla viser, kan styres."""
    do, ident, value = str(body.get("do")), body.get("id"), body.get("value")
    if do in ("alt_av", "rom_av", "rom_pa", "rom_nivaa"):
        rooms = view["rooms"] if do == "alt_av" else [r for r in view["rooms"] if r["id"] == ident]
        lights = [x for r in rooms for x in r["lights"] if x["ok"]]
        if do in ("alt_av", "rom_av") or (do == "rom_nivaa" and _percent(value) == 0):
            lights = [x for x in lights if x["on"]]
            return _split(lights, "turn_off", {})
        if do == "rom_pa":
            return _split(lights, "turn_on", {})
        dim, rest = [x for x in lights if x["dim"]], [x for x in lights if not x["dim"]]
        return [*_split(dim, "turn_on", {"brightness_pct": _percent(value)}), *([] if dim else _split(rest, "turn_on", {}))]
    for r in view["rooms"]:
        for kind in ("lights", "heat", "media", "doors"):
            x = next((x for x in r[kind] if x["id"] == ident), None)
            if x is not None:
                if not x["ok"]:
                    raise EngineError("ikke_kontakt", f"Får ikke kontakt med {x['name']} nå.")
                return [(*_one(kind, x, do, value, adult), [ident])]
    raise EngineError("ukjent", "Finnes ikke.")


def _percent(value: Any) -> int:
    n = _number(value)
    if n is None or not 0 <= n <= 100:
        raise EngineError("ugyldig", "Ugyldig forespørsel.")
    return round(n)


def _split(lights: list[dict[str, Any]], service: str, data: dict[str, Any]) -> list[tuple[str, str, dict[str, Any], list[str]]]:
    by: dict[str, list[str]] = {}
    for x in lights:
        by.setdefault(x["id"].split(".")[0], []).append(x["id"])
    return [(domain, service, data, ids) for domain, ids in by.items()]


def _one(kind: str, x: dict[str, Any], do: str, value: Any, adult: bool) -> tuple[str, str, dict[str, Any]]:
    domain = x["id"].split(".")[0]
    if kind == "lights" and do in ("pa", "av"):
        return domain, "turn_on" if do == "pa" else "turn_off", {}
    if kind == "lights" and do == "nivaa" and x["dim"]:
        n = _percent(value)
        return (domain, "turn_on", {"brightness_pct": n}) if n else (domain, "turn_off", {})
    if kind == "lights" and do == "varme" and x.get("ct"):
        n = _number(value)
        if n is None:
            raise EngineError("ugyldig", "Ugyldig forespørsel.")
        return domain, "turn_on", {"color_temp_kelvin": round(max(x["ct"][0], min(x["ct"][1], n)))}
    if kind == "lights" and do == "farge" and x.get("rgb"):
        if not re.fullmatch(r"#[0-9a-f]{6}", str(value)):
            raise EngineError("ugyldig", "Ugyldig forespørsel.")
        return domain, "turn_on", {"rgb_color": [int(value[i:i + 2], 16) for i in (1, 3, 5)]}
    if kind == "heat" and do == "grader" and x["set"]:
        n = _number(value)
        if n is None:
            raise EngineError("ugyldig", "Ugyldig forespørsel.")
        return domain, "set_temperature", {"temperature": max(x["min"], min(x["max"], round(n * 2) / 2))}
    if kind == "media":
        if do == "spill" and x["play"]:
            return domain, "media_play_pause", {}
        if do == "neste" and x["next"]:
            return domain, "media_next_track", {}
        if do == "forrige" and x["previous"]:
            return domain, "media_previous_track", {}
        if do == "volum" and x["volume"] is not None:
            return domain, "volume_set", {"volume_level": _percent(value) / 100}
    if kind == "doors" and domain in ("lock", "cover"):
        if do in ("las", "lukk"):
            return domain, "lock" if domain == "lock" else "close_cover", {}
        if do == "stopp" and domain == "cover":
            return domain, "stop_cover", {}
        if do == "apne":
            if x["kind"] in ("las", "port") and not adult:
                raise EngineError("pin_kreves", "Tast PIN-koden.")
            return domain, "unlock" if domain == "lock" else "open_cover", {}
    raise EngineError("ukjent_handling", "Ukjent handling.")
