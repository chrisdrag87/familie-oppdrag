"""Huset følger med: oppdrag som dukker opp når oppvaskmaskinen er ferdig, dunken skal ut, eller noe annet i huset trenger noen. Ren Python, uten Home Assistant.

En regel er {"id", "kind", "name", "entity"}, og det den husker: "run" (i gang siden), "low" (stille siden), "last" (siste lesing), "ready" (klar siden), "asked" (foreldrene er spurt siden), "full" (maskinen er ferdig, og ingen har tømt den siden).
En regel gjelder enten barna eller de voksne. Barna har den som oppdrag hos seg. For de voksne står "adults" (hvem) og "task" (hva) på regelen, og "done" når en av dem har krysset av.
Med "ask" får barna oppdraget først når en voksen har svart ja på telefonen.
"""
from __future__ import annotations

import re
import secrets
from datetime import date, datetime, timedelta
from typing import Any

from .engine import EngineError

MAX_RULES = 20
# type: navn, oppdraget som foreslås, hvordan det kjennes igjen, og for strømmålere: i gang over, stille under, hvor lenge stille
KINDS: dict[str, dict[str, Any]] = {
    "oppvask": {"name": "Oppvaskmaskinen", "task": "Tømme oppvaskmaskinen", "words": r"oppvask|opvask|dish", "power": (25, 6, 20)},
    "vask": {"name": "Vaskemaskinen", "task": "Henge opp klesvasken", "words": r"vaskemaskin|klesvask|washing|washer|laundry", "power": (20, 6, 5)},
    "tork": {"name": "Tørketrommelen", "task": "Brette tørt tøy", "words": r"tørketrommel|torketrommel|tørretumbler|toerretumbler|dryer|tumble", "power": (80, 15, 5)},
    "avfall": {"name": "Dunkene", "task": "Sette ut dunkene", "words": "", "power": None},
    "post": {"name": "Posten", "task": "Hente posten", "words": "", "power": None},
    "annet": {"name": "", "task": "", "words": "", "power": None},
}
OWN = ("avfall", "post")  # tavla vet selv når, uten sensor
RUN = {"on", "run", "running", "in_use", "inuse", "active", "started", "in_progress", "program_running", "washing", "wash", "main_wash", "pre_wash", "prewash", "rinsing", "rinse", "spinning", "spin", "drying", "dry", "cooling", "cooling_down", "heating"}
END = {"finished", "finish", "end", "ended", "complete", "completed", "done", "program_ended", "program_finished", "ferdig"}
IDLE = {"off", "idle", "ready", "standby", "stop", "stopped", "inactive", "not_running", "power_off"}
SHORTEST = timedelta(minutes=8)  # kortere enn dette er ikke et program
STATE = ("run", "low", "last", "ready", "asked", "day", "full", "done")
MACHINES = ("oppvask", "vask", "tork")


def read(rule: dict[str, Any], state: str | None, unit: str | None) -> str | None:
    """«run», «idle» eller «end». None når det ikke sier noe sikkert, og da endres ingenting."""
    if state is None or state in ("unavailable", "unknown", ""):
        return None
    limits = KINDS[rule["kind"]]["power"]
    if unit in ("W", "kW") and limits:
        try:
            watts = float(state) * (1000 if unit == "kW" else 1)
        except ValueError:
            return None
        return "run" if watts >= limits[0] else "idle" if watts <= limits[1] else "middle"
    word = re.sub(r"[\s-]+", "_", state.rsplit(".", 1)[-1].strip().casefold())
    return "run" if word in RUN else "end" if word in END else "idle" if word in IDLE else None


def _at(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def signal(rule: dict[str, Any], stamp: str) -> None:
    """Noe er ferdig: spør foreldrene først, eller legg ut oppdraget med en gang."""
    rule.update(ready=None, asked=stamp) if rule.get("ask") else rule.update(ready=stamp, asked=None)
    rule["done"] = None
    if rule["kind"] in MACHINES:
        rule["full"] = stamp


def settle(rule: dict[str, Any]) -> None:
    rule.update(ready=None, asked=None, full=None, done=None)


ENDS = re.compile(r"finish|end_?time|complet|slutt|ferdig|færdig|sluttid", re.IGNORECASE)
LEFT = re.compile(r"remain|time_?left|gjenst|resttid|tilbage", re.IGNORECASE)


def minutes_left(near: list[dict[str, Any]], now: datetime) -> int | None:
    """Minuttene igjen, når maskinen selv oppgir det. near er sensorene på samme enhet: id, name, state, unit, device_class."""
    for s in near:
        words = f"{s['id']} {s['name']}"
        try:
            if s.get("device_class") == "timestamp" and (ENDS.search(words) or LEFT.search(words)):
                left = (datetime.fromisoformat(s["state"]) - now).total_seconds() / 60
            elif s.get("unit") in ("min", "h", "s") and LEFT.search(words):
                left = float(s["state"]) * {"min": 1, "h": 60, "s": 1 / 60}[s["unit"]]
            else:
                continue
        except (TypeError, ValueError):
            continue
        if 0 < left < 24 * 60:
            return max(1, round(left))
    return None


def machine(rule: dict[str, Any], left: int | None = None, ok: bool = True) -> dict[str, Any]:
    """Slik maskinen vises på Styring."""
    done = rule.get("full") or rule.get("ready") or rule.get("asked")
    state = "gaar" if rule.get("run") and not done else "ferdig" if done else "stille"
    return {"id": rule["id"], "name": rule["name"], "kind": rule["kind"], "state": state, "at": done or rule.get("run"), "left": left if state == "gaar" else None, "ok": ok, "maskin": True}


def step(rule: dict[str, Any], reading: str | None, now: datetime, power: bool = False) -> bool:
    """Ta inn en ny lesing. Sant når noe endret seg som må lagres."""
    if reading is None:
        return False
    before = {k: rule.get(k) for k in STATE}
    stamp = now.isoformat()
    if rule["kind"] == "annet":  # på betyr at noen må gjøre noe, av at det er ordnet
        if reading == "run" and before["last"] not in (None, "run"):
            signal(rule, stamp)
        elif reading != "run" and before["last"] != reading:  # bare når den slår seg av, så det noen har lagt ut selv, blir liggende
            settle(rule)
        rule["last"] = reading
        return before != {k: rule.get(k) for k in STATE}
    if reading == "run":
        rule["run"] = rule.get("run") or stamp
        rule["low"] = None
        if (rule.get("ready") or rule.get("asked") or rule.get("full")) and now - _at(rule["run"]) >= timedelta(minutes=3):  # startet på nytt, så noen har tømt den
            settle(rule)
    elif reading == "middle":
        rule["low"] = None
    elif reading == "end":
        if before["last"] not in (None, "end"):
            signal(rule, stamp)
        rule.update(run=None, low=None)
    elif rule.get("run"):
        rule["low"] = rule.get("low") or stamp
        if now - _at(rule["low"]) >= timedelta(minutes=KINDS[rule["kind"]]["power"][2] if power else 0):
            if _at(rule["low"]) - _at(rule["run"]) >= SHORTEST:
                signal(rule, stamp)
            rule.update(run=None, low=None)
    rule["last"] = reading
    return before != {k: rule.get(k) for k in STATE}


def bins(rule: dict[str, Any], days: list[str], now: datetime) -> bool:
    """Dunkene skal ut fra ettermiddagen før de tømmes, og fram til klokka tolv den dagen."""
    today, tomorrow = now.date().isoformat(), (now.date() + timedelta(days=1)).isoformat()
    day = today if today in days and now.hour < 12 else tomorrow if tomorrow in days and now.hour >= 16 else None
    if day and rule.get("day") != day:
        rule["day"] = day
        signal(rule, now.isoformat())
        return True
    if not day and (rule.get("ready") or rule.get("asked")):
        settle(rule)
        return True
    return False


def post(rule: dict[str, Any], days: list[str], now: datetime) -> bool:
    """Posten kan hentes fra klokka 15 de dagene den kommer, og ut kvelden."""
    today = now.date().isoformat()
    due = today in days and 15 <= now.hour < 21
    if due and rule.get("day") != today:
        rule["day"] = today
        signal(rule, now.isoformat())
        return True
    if not due and (rule.get("ready") or rule.get("asked")):
        settle(rule)
        return True
    return False


def save(rules: list[dict[str, Any]], body: dict[str, Any]) -> dict[str, Any]:
    kind = body.get("kind")
    if kind not in KINDS:
        raise EngineError("ugyldig", "Velg hva huset skal følge med på.")
    grown = list(body.get("adults") or [])
    if grown and body.get("kids"):
        raise EngineError("ugyldig", "Velg enten barna eller de voksne.")
    old = next((r for r in rules if r["id"] == body.get("id")), None)
    entity = str(body.get("entity") or "") or None
    if kind in OWN or (body.get("manual") and not entity):  # uten sensor sier familien fra selv
        entity = None
        if kind in OWN and any(r["kind"] == kind and r is not old for r in rules):
            raise EngineError("finnes", f"{KINDS[kind]['name']} følges med på fra før.")
    elif not re.fullmatch(r"(?:sensor|binary_sensor|input_boolean|switch)\.\w+", entity or ""):
        raise EngineError("mangler_sensor", "Velg hva i Home Assistant det gjelder.")
    name = re.sub(r"\s+", " ", str(body.get("name") or KINDS[kind]["name"])).strip()[:40]
    if not name:
        raise EngineError("mangler_navn", "Skriv et navn.")
    if any(r is not old and r["name"].casefold() == name.casefold() for r in rules):
        raise EngineError("finnes", f"{name} er lagt inn fra før. Trykk på den for å endre den, eller gi denne et annet navn.")
    if old is None:
        if len(rules) >= MAX_RULES:
            raise EngineError("fullt", f"Det er plass til {MAX_RULES}.")
        old = {"id": secrets.token_hex(4)}
        rules.append(old)
    if old.get("entity") != entity or old.get("kind") != kind:
        old.update(dict.fromkeys(STATE))
    ask = bool(body.get("ask", old.get("ask"))) and (entity is not None or kind in OWN) and not grown  # uten sensor er det en voksen som sier fra
    if old.get("asked") and not ask:
        old.update(ready=old["asked"], asked=None)
    old.update(kind=kind, name=name, entity=entity, ask=ask, adults=grown, task=body.get("task") if grown else None)
    return old


def takers(rule: dict[str, Any], cards: list[str]) -> list[str]:
    """De voksne som kan ta oppgaven. cards er de som har kort på tavla nå."""
    return [i for i in cards if i in (rule.get("adults") or [])]


def for_adults(rules: list[dict[str, Any]], cards: list[str], today: date) -> list[dict[str, Any]]:
    """Det som står på kortene til de voksne, i samme form som oppgavene deres. Når en har krysset av, står det bare hos den, så det kan angres samme dag."""
    out = []
    for r in rules:
        who, done = takers(r, cards), r.get("done")
        if not r.get("ready"):
            who = [i for i in who if done and i == done["by"] and done["at"][:10] == today.isoformat()]
        if who:
            out.append({"id": r["id"], "text": r["task"], "person": who[0] if len(who) == 1 else None, "who": who, "weekly": False, "day": 0, "late": None, "done": not r.get("ready"), "by": None if r.get("ready") else who[0]})
    return out


def tick(rules: list[dict[str, Any]], ident: Any, on: Any, by: Any, cards: list[str], now: datetime) -> dict[str, Any] | None:
    """Den første som krysser av, tar oppgaven. Et trykk til angrer, så lenge ingenting nytt har skjedd. Gir regelen når trykket endret noe."""
    rule = next((r for r in rules if r["id"] == ident and by in takers(r, cards)), None)
    if rule is None:
        raise EngineError("ukjent", "Fant ikke oppgaven.")
    done = rule.get("done")
    if on and rule.get("ready"):
        rule.update(done={"by": by, "at": now.isoformat(), "ready": rule["ready"], "full": rule.get("full")}, ready=None, full=None)
    elif on and not (done and done["by"] == by):
        raise EngineError("opptatt", "Oppgaven er alt tatt.")
    elif not on and done and done["by"] == by and done["at"][:10] == now.date().isoformat():
        rule.update(ready=done["ready"], full=done["full"], done=None)
    else:
        return None
    return rule


def forget(rules: list[dict[str, Any]], person: str) -> None:
    for r in rules:
        if person in (r.get("adults") or []):
            r["adults"] = [i for i in r["adults"] if i != person]


def check(rules: list[dict[str, Any]], ident: str | None, name: str, chosen: list[str], tasks: dict[str, dict[str, dict[str, Any]]]) -> None:
    """Et oppdrag kan bare følge én ting i huset. Ellers ville den nye tatt det fra den gamle."""
    names = {r["id"]: r["name"] for r in rules}
    for kid in chosen:
        for t in tasks[kid].values():
            if t["name"].casefold() == name.casefold() and t.get("when") in names and t["when"] != ident:
                raise EngineError("opptatt", f"{t['name']} følger {names[t['when']]} fra før. Gi oppdraget et annet navn.")


def plan(rule: dict[str, Any], name: str, chosen: list[str], tasks: dict[str, dict[str, dict[str, Any]]], new: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    """Hva som må lagres eller slettes hos barna. Oppdrag regelen selv laget, slettes når de ikke trengs. De som fantes fra før, blir vanlige igjen."""
    out, made = [], rule.get("made") or {}
    for kid, theirs in tasks.items():
        linked = [t for t in theirs.values() if t.get("when") == rule["id"]]
        use = None
        if kid in chosen:
            same = [t for t in theirs.values() if t["name"].casefold() == name.casefold()]
            use = next((t for t in same if t in linked), None) or next(iter(same), None) or next(iter(linked), None)  # nytt navn på samme oppdrag beholder belønningen
            base = {**use, "active": True, "max_per_day": max(2, use["max_per_day"])} if use else new
            out.append(("save", kid, {**base, "name": use["name"] if same and use else name, "when": rule["id"]}))
        for t in linked:
            if t is not use:
                out.append(("delete", kid, t) if t["id"] in made.get(kid, []) else ("save", kid, {**t, "when": None}))
    return out


def suggest(kind: str, states: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Det familien kan velge mellom, det mest sannsynlige først. states: id, name, state, unit, device_class."""
    words, out = KINDS[kind]["words"], []
    for s in states:
        domain = s["id"].split(".")[0]
        if kind == "annet":
            if domain in ("binary_sensor", "input_boolean"):
                out.append((0, s))
            continue
        hit = bool(re.search(words, f"{s['id']} {s['name']}", re.IGNORECASE)) if words else False
        power = domain == "sensor" and s.get("unit") in ("W", "kW")
        useful = power or (domain == "binary_sensor" and s.get("device_class") in ("running", "power", "plug", None) and hit) or (hit and read({"kind": kind}, s["state"], s.get("unit")) and domain in ("sensor", "switch"))
        if useful:
            out.append((0 if hit and not power else 1 if hit else 2, s))
    return [{"id": s["id"], "name": s["name"], "hit": rank < 2 and kind != "annet"} for rank, s in sorted(out, key=lambda x: (x[0], x[1]["name"].casefold()))]
