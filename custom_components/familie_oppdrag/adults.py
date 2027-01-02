"""Oppgavene til de voksne. Ingen belønning og ingen godkjenning: den som gjør det, krysser av, og så er det gjort. Ren Python, uten Home Assistant.

En oppgave er {"id", "text", "person", "days", "date", "since"}. person er None når den som får tid, tar den. days er faste ukedager (0 er mandag), ellers gjelder date.
Det den husker: "last" (dagen den sist ble gjort for), "at" (når det ble krysset av), "by" (hvem), og "prev" (last før det, så et trykk kan angres).
Det som ikke ble gjort, blir liggende til neste gang det skal gjøres.

Historikken ligger i en egen fil, med én linje for hvert trykk. Den husker teksten slik den var, så den står også når oppgaven er endret eller borte.
"""
from __future__ import annotations

import secrets
from datetime import date, datetime, timedelta
from typing import Any

from .engine import EngineError

SETTINGS: dict[str, Any] = {"on": False, "off": [], "log": True}  # off: voksne som ikke skal ha kort. log: om det som gjøres, skrives i historikken
MAX, AHEAD = 100, 6


def grown(people: list[dict[str, Any]]) -> list[str]:
    return [p["id"] for p in people if not (p.get("kid") or p.get("school"))]


def cards(chosen: dict[str, Any], people: list[dict[str, Any]]) -> list[str]:
    """De voksne som har kort på tavla."""
    return [i for i in grown(people) if i not in chosen["off"]] if chosen["on"] else []


def settings(old: dict[str, Any], body: dict[str, Any], people: list[dict[str, Any]]) -> dict[str, Any]:
    known = grown(people)
    return {"on": bool(body.get("on", old["on"])), "off": [i for i in known if i in body.get("off", old["off"])], "log": bool(body.get("log", old.get("log", True)))}


def save(tasks: list[dict[str, Any]], body: dict[str, Any], people: list[dict[str, Any]], today: date) -> dict[str, Any]:
    text = " ".join(str(body.get("text") or "").split())[:80]
    if not text:
        raise EngineError("mangler_tekst", "Skriv hva som skal gjøres.")
    days = sorted({int(d) for d in body.get("days") or [] if str(d) in ("0", "1", "2", "3", "4", "5", "6")})
    day = None if days else date.fromisoformat(str(body.get("date") or today.isoformat())[:10]).isoformat()
    item = {"text": text, "person": body.get("person") if body.get("person") in grown(people) else None, "days": days, "date": day}
    old = next((t for t in tasks if t["id"] == body.get("id")), None)
    if old is None:
        if len(tasks) >= MAX:
            raise EngineError("fullt", f"Det er plass til {MAX}.")
        old = {"id": secrets.token_hex(4), "since": today.isoformat()}
        tasks.append(old)
    elif (old["days"], old["date"]) != (days, day):  # en ny dag er en ny start
        old.update(since=today.isoformat(), last=None, at=None, by=None, prev=None)
    old.update(item)
    return old


def due(task: dict[str, Any], today: date) -> date | None:
    """Dagen oppgaven gjelder nå. Kan ha vært, når den ikke er gjort."""
    last = date.fromisoformat(task["last"]) if task.get("last") else None
    if not task["days"]:
        return None if last else date.fromisoformat(task["date"])
    since = date.fromisoformat(task["since"])
    behind = next((d for n in range(7) if (d := today - timedelta(days=n)).weekday() in task["days"]), None)
    if behind and behind >= since and (last is None or behind > last):
        return behind
    return next((d for n in range(1, 15) if (d := today + timedelta(days=n)).weekday() in task["days"] and (last is None or d > last)), None)


def tick(tasks: list[dict[str, Any]], ident: Any, on: Any, by: Any, people: list[dict[str, Any]], today: date) -> dict[str, Any] | None:
    """Oppgaven, når trykket endret noe."""
    task = next((t for t in tasks if t["id"] == ident), None)
    if task is None:
        raise EngineError("ukjent", "Fant ikke oppgaven.")
    done = task.get("at") == today.isoformat()
    if on and not done and (day := due(task, today)):
        task.update(prev=task.get("last"), last=day.isoformat(), at=today.isoformat(), by=by if by in grown(people) else None)
    elif not on and done:
        task.update(last=task.get("prev"), prev=None, at=None, by=None)
    else:
        return None
    return task


def event(ident: str, text: str, by: str | None, done: bool, now: datetime) -> dict[str, Any]:
    """Linjen i historikken. ident er det samme når noe krysses av og når det angres."""
    base = {"ts": now.isoformat(timespec="seconds"), "type": "adult_done" if done else "adult_undone", "task": ident}
    return {**base, "text": text, "by": by} if done else base


def history(events: list[Any], people: list[dict[str, Any]], limit: int) -> dict[str, Any]:
    """Det som er gjort, nyeste først. Det som ble angret, er ikke med. Navnet slås opp når det vises, så den som er slettet, står uten navn."""
    known, out = {p["id"] for p in people}, []
    for e in events:
        try:
            day = datetime.fromisoformat(e["ts"]).date()
            if e["type"] == "adult_done":
                out.append({"day": day, "task": e["task"], "ts": e["ts"], "text": str(e["text"]), "by": e["by"] if e["by"] in known else None})
            elif e["type"] == "adult_undone":  # kan bare angres samme dag
                hit = next((n for n in range(len(out) - 1, -1, -1) if out[n]["day"] != day or out[n]["task"] == e["task"]), None)
                if hit is not None and out[hit]["day"] == day:
                    del out[hit]
        except (KeyError, TypeError, ValueError):  # en linje noen har rettet på for hånd
            continue
    return {"done": [{k: x[k] for k in ("ts", "text", "by")} for x in reversed(out[-limit:])], "more": len(out) > limit}


def tidy(tasks: list[dict[str, Any]], today: date) -> list[dict[str, Any]]:
    """Det som skulle gjøres én gang, og er gjort en tidligere dag, trengs ikke mer."""
    return [t for t in tasks if t["days"] or not t.get("at") or t["at"] >= today.isoformat()]


def forget(tasks: list[dict[str, Any]], person: str) -> list[dict[str, Any]]:
    for t in tasks:
        if t.get("by") == person:
            t["by"] = None
    return [t for t in tasks if t["person"] != person]


def view(tasks: list[dict[str, Any]], chosen: dict[str, Any], people: list[dict[str, Any]], today: date, house: list[dict[str, Any]] | None = None) -> dict[str, Any] | None:
    """day er antall dager fram, og 0 for det som skal gjøres nå. late er dagen det egentlig gjaldt. all er det som kan endres. house er det fra Huset følger med, og står først."""
    who = cards(chosen, people)
    if not who:
        return None
    out = list(house or [])
    for t in tasks:
        done = t.get("at") == today.isoformat()
        day = date.fromisoformat(t["last"]) if done else due(t, today)
        if day is None or (day - today).days > AHEAD:
            continue
        out.append({"id": t["id"], "text": t["text"], "person": t["person"], "weekly": bool(t["days"]), "day": max(0, (day - today).days), "late": day.isoformat() if day < today and not done else None, "done": done, "by": t.get("by") if done else None})
    return {"who": who, "log": chosen.get("log", True), "tasks": sorted(out, key=lambda x: x["day"]), "all": [{k: t[k] for k in ("id", "text", "person", "days", "date")} for t in tasks]}
