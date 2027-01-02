"""Det som er med i feilrapporten. Ren Python, uten Home Assistant.

Rapporten sendes av folk vi ikke kjenner, ofte til en åpen side. Derfor bygges den av det som er trygt, og ikke ved å stryke ut det som ikke er det:
bare antall, valg og typer. Navn, adresser, avtaler, beskjeder, sensornavn, koder og beløp som er tjent, er aldri med.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .board import Board

COUNTED = ("dinners", "dishes", "recipes", "remember", "messages", "countdowns", "places", "free", "shopping", "aisles", "schools", "red", "trips", "drivers", "plans")
DRIVE = ("auto", "remind", "time", "lead", "phone", "places", "mode", "locate", "maps")
DOMAINS = ("calendar", "todo", "weather", "avfall", "mealie")


def board(b: Board) -> dict[str, Any]:
    people = b.people
    return {
        "look": b.theme, "children_pages": b.pages, "country": b.country,
        "count": {k: len(getattr(b, k)) for k in COUNTED},
        "people": {"adults": sum(not (p.get("kid") or p.get("school")) for p in people), "children": sum(bool(p.get("kid") or p.get("school")) for p in people),
                   "with_person": sum(bool(p.get("tracker")) for p in people), "with_phone": sum(bool(p.get("phone")) for p in people), "own_calendars": sum(len(p.get("calendars") or []) for p in people)},
        "two_homes": [{k: plan[k] for k in ("kind", "even", "day", "at", "until", "extra") if k in plan} for p in people if (plan := (p.get("stay") or {}).get("plan"))],
        "tablets": [{"scope": t.get("scope"), "used": bool(t.get("seen"))} for t in b.tablets],
        "adult_tasks": {"on": bool(b.adult["on"]), "tasks": len(b.adult_tasks)},
        "house": [{"kind": r.get("kind"), "sensor": bool(r.get("entity")), "ask": bool(r.get("ask")), "ready": bool(r.get("ready"))} for r in b.house],
        "stops": [{"source": s.get("source"), "lines": len(s.get("routes") or [])} for s in b.stops],
        "waste": {"looked_up": bool(b.waste["address"]), "own_plans": len(b.waste["plans"])},
        "mail": {"looked_up": bool(b.mail["code"]), "own_days": bool(b.mail["plan"])},
        "leaving": {**{k: b.drive.get(k) for k in DRIVE}, "light": bool(b.drive.get("light")), "speaker": bool(b.drive.get("speaker")), "located": len(b.drive.get("locate_who") or [])},
        "mealie": {"on": b.from_mealie, "answers": bool(b.mealie["ok"]), "days": len(b.mealie["days"]), "recipes": len(b.mealie["recipes"])},
        "cook": {k: b.cook[k] for k in ("on", "lead")}, "remind": {k: b.remind[k] for k in ("on", "time")},
        "show": {k: b.show[k] for k in ("on", "after", "every", "night", "from", "to")}, "feed": bool(b.feed["on"]), "marks": b.marks, "setup_hidden": bool(b.guide["hidden"]),
    }


def problems(keys: list[str]) -> dict[str, int]:
    """Hva som ikke svarer, uten navnet på det."""
    out: dict[str, int] = {}
    for k in keys:
        kind = k.split(".")[0] if k.split(".")[0] in DOMAINS else k.split(" ")[0] if k.split(" ")[0] in ("entur", "transitous") else "annet"
        out[kind] = out.get(kind, 0) + 1
    return out
