"""Middagene fra Mealie, gjort om til det tavla bruker fra før. Ren Python, uten Home Assistant.

Svarene kommer fra handlingene `mealie.get_mealplan` og `mealie.get_recipe` i Home Assistant. Det som er hentet, lagres sammen med tavla,
så planen kan vises også når Mealie ikke svarer. Familiens egne middager og retter røres aldri herfra.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any
from urllib.parse import quote

from . import recipes

DOMAIN = "mealie"
BACK, AHEAD = 14, 42  # så langt tilbake og fram planen hentes, i dager
SECONDS, RETRY, RECIPE_SECONDS = 120, 60, 1800
MAX_KEPT, MAX_MEALS = 200, 6
EMPTY: dict[str, Any] = {"entry": None, "at": None, "ok": True, "days": {}, "dishes": {}, "recipes": {}, "cooks": {}}
_UUID = re.compile(r"[0-9a-fA-F]{8}(?:-?[0-9a-fA-F]{4}){3}-?[0-9a-fA-F]{12}")


def load(data: Any) -> dict[str, Any]:
    data = data if isinstance(data, dict) else {}
    return {k: type(v)(data.get(k) or v) if isinstance(v, dict) else data.get(k, v) for k, v in EMPTY.items()}


def _text(value: Any, limit: int) -> str:
    return re.sub(r"\s+", " ", recipes.plain(value)).strip()[:limit]


def _ident(kind: str, value: str) -> str:
    """Blir en del av et filnavn, så det som står i Mealie brukes aldri rett fram."""
    return kind + hashlib.sha1(value.encode(), usedforsecurity=False).hexdigest()[:15]


# ---------- planen ----------
def plan(entry: str, raw: Any) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    """Middagene for hver dag, og oppskriftene de bruker. En middag kan være bare tekst, og en dag kan ha flere."""
    days: dict[str, list[dict[str, Any]]] = {}
    found: dict[str, dict[str, Any]] = {}
    for meal in raw if isinstance(raw, list) else []:
        if not isinstance(meal, dict) or str(meal.get("entry_type")) != "dinner":
            continue
        day, recipe = str(meal.get("mealplan_date"))[:10], meal.get("recipe") or None
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", day):
            continue
        title, note = _text(meal.get("title"), 80), _text(meal.get("description"), 300)
        if recipe and recipe.get("recipe_id"):
            rid = str(recipe["recipe_id"])
            one = {"dish": _ident("m", f"{entry} {rid}"), "name": _text(recipe.get("name"), 80) or title, "note": note}
            found[one["dish"]] = {"recipe_id": rid, "name": one["name"], "mark": _mark(recipe)}
        else:
            name = title or note[:80]
            one = {"dish": _ident("t", f"{entry} {name.casefold()}"), "name": name, "note": note if title else ""}
        meals = days.setdefault(day, [])
        if one["name"] and len(meals) < MAX_MEALS and all(x["dish"] != one["dish"] for x in meals):
            meals.append(one)
    for meals in days.values():
        meals.sort(key=lambda x: x["dish"] not in found)  # den med oppskrift først, så dagen får bilde
    used = {x["dish"] for meals in days.values() for x in meals}  # det som ikke fikk plass, skal heller ikke hentes
    return {d: m for d, m in sorted(days.items()) if m}, {i: x for i, x in found.items() if i in used}


def _mark(recipe: dict[str, Any]) -> str:
    """Endrer seg når det vi ser av oppskriften i planen, er endret. Da hentes den på nytt med en gang."""
    return "|".join(str(recipe.get(k) or "") for k in ("name", "image", "total_time", "prep_time", "perform_time", "recipe_servings", "recipe_yield_quantity"))


def dinners(state: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Samme form som middagene familien legger inn selv. `parts` er med når det er flere på samme dag."""
    return {day: {"mealie": True, "dish": meals[0]["dish"], "name": ", ".join(x["name"] for x in meals), "cook": state["cooks"].get(day), **({"note": meals[0]["note"]} if meals[0]["note"] else {}),
                  **({"parts": [{"dish": x["dish"], "name": x["name"], "note": x["note"]} for x in meals]} if len(meals) > 1 else {})} for day, meals in state["days"].items()}


# ---------- oppskriften ----------
def minutes(value: Any) -> int | None:
    """Tiden er fri tekst i Mealie: «1 hour 20 minutes», «1 time», «45 min», «PT1H20M» eller bare «45»."""
    text = str(value or "").strip().lower().replace(",", ".")
    if iso := re.fullmatch(r"p(?:(\d+)d)?t?(?:(\d+)h)?(?:(\d+)m)?(?:[\d.]+s)?", text):
        total = float((int(iso[1] or 0) * 24 + int(iso[2] or 0)) * 60 + int(iso[3] or 0))
    elif clock := re.fullmatch(r"(\d{1,2}):(\d\d)", text):
        total = float(int(clock[1]) * 60 + int(clock[2]))
    elif re.fullmatch(r"\d+(?:\.\d+)?", text):
        total = float(text)
    else:
        total = 0.0
        for number, unit in re.findall(r"(\d+\s+\d/\d|\d+/\d+|\d+\s*[¼½¾]|\d+(?:\.\d+)?|[¼½¾])\s*([a-zæøå]+)", text):
            size = 1440 if unit.startswith(("d", "ta")) else 60 if unit.startswith(("h", "t", "st", "u")) else 1 if unit.startswith("m") else 0
            total += recipes.number(number) * size
    return min(round(total), 1440 * 7) or None


def _time(raw: dict[str, Any]) -> int | None:
    def one(key: str) -> int | None:
        seconds = raw.get(f"{key}_seconds")
        return round(seconds / 60) if isinstance(seconds, (int, float)) and seconds > 0 else minutes(raw.get(key))
    return one("total_time") or ((one("prep_time") or 0) + (one("perform_time") or 0)) or None


def _amount(value: Any) -> str:
    return f"{value:.3f}".rstrip("0").rstrip(".").replace(".", ",") if isinstance(value, (int, float)) and value > 0 else ""


def _ingredient(x: dict[str, Any]) -> str:
    """Linja slik man leser den. Mealie har mengde, enhet og vare hver for seg, eller alt som fri tekst i merknaden."""
    food, unit, note, amount = x.get("food") or {}, x.get("unit") or {}, _text(x.get("note"), 200), _amount(x.get("quantity"))
    many = isinstance(x.get("quantity"), (int, float)) and x["quantity"] > 1
    name = _text((many and not unit and food.get("plural_name")) or food.get("name") or (x.get("referenced_recipe") or {}).get("name"), 120)
    if not name:
        if not note:
            return _text(x.get("display") or x.get("original_text"), 200)
        if re.match(r"[\d¼½¾⅓⅔⅛]", note):  # mengden står alt i teksten
            return note
    measure = ""
    if amount and unit:
        short = unit.get("abbreviation") if unit.get("use_abbreviation") else None
        measure = _text(short or (many and unit.get("plural_name")) or unit.get("name") or unit.get("abbreviation"), 30)
    return " ".join(p for p in (amount, measure, f"{name}, {note}" if name and note else name or note) if p)[:200]


def recipe(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict) or not _text(raw.get("name"), 80):
        return None
    lines: list[dict[str, str]] = []
    group = ""
    for x in raw.get("ingredients") or []:
        group = _text(x.get("title"), 60).rstrip(": ") or group  # tittelen står bare på den første i hver gruppe
        if text := _ingredient(x):
            lines.append({"group": group, "text": text})
    steps: list[dict[str, str]] = []
    group = ""
    for x in raw.get("instructions") or []:
        group = _text(x.get("title"), 60).rstrip(": ") or group
        steps += recipes._steps(x.get("text"), group)
    servings = raw.get("recipe_servings")
    portions = round(servings) if isinstance(servings, (int, float)) and 1 <= servings <= recipes.MAX_PORTIONS else None
    return {"name": _text(raw["name"], 80), "url": None, "site": None, "lines": lines[:recipes.MAX_LINES], "steps": steps[:recipes.MAX_STEPS], "portions": portions, "minutes": _time(raw),
            "image": str(raw["image"])[:80] if raw.get("image") else None}


def picture(host: Any, recipe_id: str) -> str | None:
    """Adressen til bildet. Det ligger åpent i Mealie, så nøkkelen sendes aldri med."""
    host = str(host or "").rstrip("/")
    return f"{host}/api/media/recipes/{quote(recipe_id)}/images/min-original.webp" if host.startswith(("http://", "https://")) and _UUID.fullmatch(recipe_id) else None


# ---------- lagring ----------
def merge(old: dict[str, Any], entry: str, at: str, days: dict[str, list[dict[str, Any]]], found: dict[str, dict[str, Any]], fetched: dict[str, dict[str, Any]], photos: dict[str, str | None]) -> dict[str, Any]:
    """Planen er ny hver gang. Porsjoner, tid og kokk som er satt på tavla, følger med videre."""
    old = old if old["entry"] == entry else {**load(None), "entry": entry}
    dishes, kept = dict(old["dishes"]), dict(old["recipes"])
    for meals in days.values():
        for x in meals:
            dishes[x["dish"]] = {"id": x["dish"], "items": [], "minutes": None, **dishes.get(x["dish"], {}), "name": x["name"]}
    for ident, new in fetched.items():
        before = kept.get(ident, {})
        base = new["portions"] or 1
        want = before["want"] if before and before["want"] != (before["portions"] or 1) else base
        kept[ident] = {**{k: v for k, v in new.items() if k != "name"}, "want": want, "photo": photos.get(ident, before.get("photo") if new["image"] else None)}
        dishes[ident] = {**dishes[ident], "items": recipes.shopping(new["lines"], want / base)[:60]}
    used = {x["dish"] for meals in days.values() for x in meals}
    spare = [i for i in dishes if i not in used]
    for ident in spare[:max(0, len(dishes) - MAX_KEPT)]:  # de eldste først
        dishes.pop(ident)
        kept.pop(ident, None)
    first = min(days, default="")
    return {"entry": entry, "at": at, "ok": True, "days": days, "dishes": dishes, "recipes": kept, "cooks": {d: c for d, c in old["cooks"].items() if d >= first}}


def same(a: dict[str, Any], b: dict[str, Any]) -> bool:
    return all(a[k] == b[k] for k in EMPTY if k != "at")
