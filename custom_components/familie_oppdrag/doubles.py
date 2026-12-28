"""Stopper dobbelt opp. Ren Python, uten Home Assistant.

Mange har skole, ferier og røde dager i Google eller iCloud fra før. Tavla legger inn det samme selv, og vet når skolen er stengt.
Derfor vises skoletiden fra tavla, og samme fridag bare én gang, uansett rekkefølgen ting ble lagt inn i.
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

SCHOOL = {"skole", "skolen", "barneskole", "ungdomsskole", "videregående", "barnehage", "barnehagen", "sfo", "aks", "skole og sfo", "skolefritidsordning",
          "school", "nursery", "preschool", "kindergarten", "daycare", "after school club", "after school care",
          "folkeskole", "folkeskolen", "børnehave", "børnehaven", "vuggestue", "vuggestuen", "gymnasium", "skole og fritidsordning"}
# Samme dag under ulike navn. Første treff gjelder
SAME = tuple((k, re.compile(v)) for k, v in (
    ("skjærtorsdag", r"skjærtorsdag|skærtorsdag|maundy thursday"), ("langfredag", r"langfredag|good friday"), ("påske2", r"(andre|anden|2) påskedag|easter monday"), ("påske1", r"(første|1) påskedag|^påskedag|easter sunday"),
    ("pinse2", r"(andre|anden|2) pinsedag|whit monday"), ("pinse1", r"(første|1) pinsedag|^pinsedag|whit sunday"), ("jul1", r"(første|1) juledag|^juledag|christmas day"), ("jul2", r"(andre|anden|2) juledag|boxing day"),
    ("nyttår", r"(første|1) nyttårsdag|nytårsdag|new year.?s day"), ("1mai", r"(første|1) mai|(første|1) maj|arbeidernes dag|labou?r day"), ("17mai", r"(syttende|17) mai|grunnlovsdag|nasjonaldag|constitution day"), ("himmelfart", r"himmelfart|ascension"),
    ("høstferie", r"høstferie|efterårsferie|autumn (half term|break|holiday)|fall break"), ("vinterferie", r"vinterferie|winter break|february half term|mid.?winter break"), ("påskeferie", r"påskeferie|easter (break|holiday)|spring break"),
    ("sommerferie", r"sommerferie|summer (break|holiday|vacation)"), ("juleferie", r"juleferie|christmas (break|holiday)"), ("nyttårsaften", r"nyttårsaften|nytårsaften|new year.?s eve"), ("lillejulaften", r"lille ?juleaften|lille ?julaften"), ("julaften", r"julaften|juleaften|christmas eve"), ("morsdag", r"^mor.?s ?dag|mother.?s day"), ("farsdag", r"^far.?s ?dag|father.?s day"),
    ("planlegging", r"planleggingsdag|pædagogisk dag|inset|teacher (training|work ?day)|staff day")))

# Familien skriver gjerne bare «Ferie». Da trenger ikke barna å stå en gang til med «Juleferie» samme dag
FREE = {"ferie", "fri", "fridag", "feriedag", "skolefri", "skoleferie", "holiday", "holidays", "vacation", "day off", "no school", "school holiday", "school holidays", "school break", "feriefri", "lukkedag"}


def plain(title: str) -> str:
    return re.sub(r"[^\w ]+", " ", str(title or "").casefold().replace("’", "")).strip()


def day_key(title: str) -> str:
    text = re.sub(r"\s+", " ", plain(title))
    return next((k for k, rx in SAME if rx.search(text)), text)


def is_school(event: dict[str, Any], people: list[dict[str, Any]]) -> bool:
    """Er dette skoletiden, lagt inn for hånd i en kalender? «Foreldremøte på skolen» er det ikke."""
    pupils = {p["id"]: p for p in people if p.get("school")}
    if not pupils or (event["people"] and not set(event["people"]) <= set(pupils)):
        return False
    text = f" {plain(event['title'])} "
    for p in people:
        text = re.sub(rf"(?<!\w){re.escape(plain(p['name']))}s?(?!\w)", " ", text)
    text = re.sub(r"\s+", " ", re.sub(r" (på|i|at|til) ", " ", text)).strip()
    places = {plain((p.get("place") or {}).get("name") or "") for p in pupils.values()} - {""}
    return text in SCHOOL or text in places


def _days(event: dict[str, Any]) -> tuple[date, date]:
    return date.fromisoformat(event["start"][:10]), date.fromisoformat(event["end"][:10]) - timedelta(days=1)


def _just_free(event: dict[str, Any]) -> bool:
    return re.sub(r"\s+", " ", plain(event["title"])) in FREE


def merge(events: list[dict[str, Any]], own: list[dict[str, Any]], people: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Avtalene fra kalenderne og det tavla lager selv, uten dobbelt opp. Gir også navnene på det som er skjult, så foreldrene kan se det."""
    hidden: list[str] = []
    keep = []
    for e in events:
        if is_school(e, people):
            hidden.append(e["title"])
        else:
            keep.append({**e, "people": list(e["people"])})
    # Skoleruta vet hva ferien heter og hvem den gjelder. «Ferie» på ett barn de samme dagene sier ikke noe mer
    off = {(i, o["start"][:10]) for o in own if o.get("all_day") and not o.get("red") and not o.get("mark") for i in o["people"]}
    window, rest = {o["start"][:10] for o in own}, []
    for e in keep:
        if e["all_day"] and e["people"] and not e.get("place") and not e.get("notes") and _just_free(e):
            a, b = _days(e)
            days = [(a + timedelta(days=n)).isoformat() for n in range((b - a).days + 1)]
            if skip := [d for d in days if all((i, d) in off for i in e["people"])]:
                if not any(min(window) <= d <= max(window) and d not in skip for d in days):
                    hidden.append(e["title"])
                    continue
                e["skip"] = skip  # helga, for eksempel, står ikke i skoleruta
        rest.append(e)
    keep = rest
    whole = [(day_key(e["title"]), *_days(e), e) for e in keep if e["all_day"]]
    out = []
    for o in own:
        if o.get("all_day"):
            day, keys = o["start"][:10], {day_key(x) for x in o["title"].split(" og ")}  # to røde dager kan falle sammen
            same = next((e for k, a, b, e in whole if k in keys and a <= date.fromisoformat(day) <= b), None)
            if same:
                if same["people"]:  # tom liste betyr allerede hele familien
                    same["people"] += [i for i in o["people"] if i not in same["people"]]
                continue
            if not o.get("red") and not o.get("mark") and o["people"]:
                away = [e for _, a, b, e in whole if a <= date.fromisoformat(day) <= b and _just_free(e) and day not in e.get("skip", ())]
                left = [i for i in o["people"] if not any(not e["people"] or i in e["people"] for e in away)]
                if not left:
                    continue
                o = {**o, "people": left}
        out.append(o)
    return keep + out, sorted(set(hidden))
