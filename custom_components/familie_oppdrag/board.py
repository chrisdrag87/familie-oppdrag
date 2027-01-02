"""Det familien selv legger inn på tavla: middager, retter, huskelister, beskjeder og nedtellinger. Ren Python, uten Home Assistant."""
from __future__ import annotations

import html
import re
import secrets
from datetime import date, datetime, time, timedelta
from typing import Any

from . import adults, central, groceries, house, mealie, recipes, rooms, stay, trips
from .engine import EngineError

MAX_TEXT = 80
MAX_PLACE = 250
MAX_NOTES = 8000
MAX_ITEMS = 60
MAX_RECIPES = 300
MAX_PEOPLE = 12
MAX_PLANS, MAX_PAGES = 60, 8
THEMES = ("huset", "kjoleskapet", "fargene", "dognet", "linja")
COLORS = ("#d6452f", "#1f78d1", "#1c8a55", "#8a4fc4", "#c2410c", "#0f7f8c", "#c0307a", "#4a5fc1", "#7a6a00", "#5f6b73")
PLACES = {"barnehage": "Barnehage", "barneskole": "Skole", "ungdomsskole": "Skole", "videregaende": "Skole"}
AVATARS = ("rev", "bjorn", "ugle", "kanin", "katt", "hund", "panda", "love", "frosk", "pingvin", "gris", "enhjorning")


def clean(value: Any, limit: int = MAX_TEXT) -> str:
    if not isinstance(value, (str, int, float)):  # en liste eller ordbok er ikke noe noen har skrevet
        return ""
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def clean_notes(value: Any) -> str:
    """Tekst over flere linjer. Linjeskiftene får stå."""
    lines = [re.sub(r"[^\S\n]+", " ", x).strip() for x in str(value or "").replace("\r", "").split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()[:MAX_NOTES]


def as_day(value: Any) -> str:
    try:
        return date.fromisoformat(str(value)).isoformat()
    except ValueError as err:
        raise EngineError("ugyldig_dag", "Ukjent dag.") from err


WHO_LINE = re.compile(r"^[^\S\n]*(?:hvem|who):(.*)$", re.IGNORECASE | re.MULTILINE)


def notes_of(description: str | None) -> str:
    """Beskrivelsen slik den skal leses. Google sender HTML, og linja som sier hvem det gjelder, vises som hoder."""
    text = str(description or "")
    if re.search(r"</?(?:br|p|div|a|b|i|u|ul|ol|li|span|strong|em)\b[^>]*>", text, re.IGNORECASE):
        text = re.sub(r"<br\s*/?>|</(?:p|div|li|ul|ol)>", "\n", text, flags=re.IGNORECASE)
        text = html.unescape(re.sub(r"</?[a-z][^>]*>", "", text, flags=re.IGNORECASE))
    return clean_notes(WHO_LINE.sub("", text, count=1))


def read_event(body: dict[str, Any], people: list[str], tz: Any) -> dict[str, Any]:
    """En avtale fra skjemaet på tavla, kontrollert og klar for kalenderen."""
    title, day = clean(body.get("title"), 120), date.fromisoformat(as_day(body.get("date")))
    if not title:
        raise EngineError("mangler_navn", "Skriv hva som skal skje.")
    last = date.fromisoformat(as_day(body.get("last") or day))
    if not day <= last <= day + timedelta(days=366):
        raise EngineError("ugyldig_tid", "Avtalen må slutte etter at den begynner.")
    out = {"title": title, "people": [p for p in people if p in (body.get("people") or [])],
           "place": clean(body.get("place"), MAX_PLACE) or None, "notes": clean_notes(body.get("notes")) or None}
    if body.get("all_day"):
        return {**out, "all_day": True, "start": day.isoformat(), "end": (last + timedelta(days=1)).isoformat()}
    try:
        start, end = (datetime.combine(d, time.fromisoformat(str(body[k])), tz) for d, k in ((day, "start"), (last, "end")))
    except (KeyError, ValueError) as err:
        raise EngineError("ugyldig_tid", "Sjekk klokkeslettet.") from err
    if end <= start:
        raise EngineError("ugyldig_tid", "Avtalen må slutte etter at den begynner.")
    return {**out, "all_day": False, "start": start.isoformat(), "end": end.isoformat()}


def who(title: str, description: str | None, owners: list[str], people: list[dict[str, Any]]) -> list[str]:
    """Hvem en avtale gjelder. Tom liste betyr hele familien.

    Først det som står i beskrivelsen («Hvem: Alex, Sam»), så eieren av kalenderen, så navn i tittelen («Alex: fotball»).
    """
    def named(text: str) -> list[str]:
        return [p["id"] for p in people if re.search(rf"(?<!\w){re.escape(p['name'])}(?!\w)", text, re.IGNORECASE)]

    line = WHO_LINE.search(re.sub(r"<br\s*/?>", "\n", description or "", flags=re.IGNORECASE))
    if line:
        return named(line.group(1))
    return owners or named(title)


def doubles_key(title: str) -> str:
    from .doubles import day_key
    return day_key(title)


class Board:
    """Alt ligger i én ordbok, så det kan lagres som det er."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        data = data or {}
        self.dinners: dict[str, dict[str, Any]] = dict(data.get("dinners", {}))
        self.dinner_at: dict[str, str] = dict(data.get("dinner_at", {}))  # dager med en annen tid enn vanlig
        self.dinner_days: dict[str, str] = dict(data.get("dinner_days", {}))  # det samme for faste ukedager, 0 er mandag
        self.dishes: dict[str, dict[str, Any]] = dict(data.get("dishes", {}))
        self.recipes: dict[str, dict[str, Any]] = dict(data.get("recipes", {}))  # én for hver rett som har oppskrift
        self.remember: list[dict[str, Any]] = list(data.get("remember", []))
        self.messages: list[dict[str, Any]] = list(data.get("messages", []))
        self.countdowns: list[dict[str, Any]] = list(data.get("countdowns", []))
        self.places: dict[str, dict[str, Any]] = dict(data.get("places", {}))  # steder familien har brukt, med reisetid
        self.count: dict[str, Any] = {"auto": True, "hidden": [], **data.get("count", {})}  # nedtelling til feriene av seg selv, og de som er tatt bort
        self.people: list[dict[str, Any]] = list(data.get("people", []))
        self.free: list[dict[str, Any]] = list(data.get("free", []))
        self.done: dict[str, list[str]] = dict(data.get("done", {}))
        self.shopping: list[dict[str, Any]] = list(data.get("shopping", []))  # brukes når familien ikke har valgt en liste i Home Assistant
        self.shop_for: dict[str, list[str]] = dict(data.get("shop_for", {}))  # hvilke retter varene er til
        self.shop_from: dict[str, dict[str, list[str]]] = dict(data.get("shop_from", {}))  # hvor mye hver rett la til. "" er det familien skrev selv
        self.shop_sections: dict[str, str] = dict(data.get("shop_sections", {}))
        self.bought: dict[str, int] = dict(data.get("bought", {}))
        self.aisles: list[str] = list(data.get("aisles", []))
        self.theme: str = data.get("theme", THEMES[0])
        self.pages: bool | None = data.get("pages")  # barnas sider og foreldresiden: følger utseendet, er enkle, eller ikke valgt ennå
        self.looks: dict[str, str] = dict(data.get("looks", {}))  # barn som har valgt sitt eget
        self.stops: list[dict[str, Any]] = list(data.get("stops", []))  # holdeplasser
        self.waste: dict[str, Any] = {"address": None, "items": [], "plans": [], "colors": {}, **data.get("waste", {})}
        self.mail: dict[str, Any] = {"country": None, "code": None, "days": [], "plan": None, **data.get("mail", {})}  # når posten kommer
        self.remind: dict[str, Any] = {"on": False, "time": "19:00", "sent": None, **data.get("remind", {})}  # varsel kvelden før tømming
        self.show: dict[str, Any] = {"on": False, "after": 5, "every": 20, "night": False, "from": "23:00", "to": "06:00", **data.get("show", {})}  # når ingen bruker tavla
        self.schools: list[dict[str, Any]] = list(data.get("schools", []))  # hvor skoleruta ble hentet, så neste kan hentes av seg selv
        self.red: dict[str, str] = dict(data.get("red", {}))  # røde dager i andre land enn Norge og Danmark
        self.feed: dict[str, Any] = {"on": False, "token": None, "parts": ["skole", "fri", "avfall"], **data.get("feed", {})}
        self.guide: dict[str, Any] = {"hidden": False, "skipped": [], **data.get("guide", {})}
        self.trips: dict[str, dict[str, Any]] = dict(data.get("trips", {}))  # det som gjelder hver gang, for hver aktivitet
        self.drivers: dict[str, dict[str, Any]] = dict(data.get("drivers", {}))  # hvem som kjører den ene gangen
        self.drive: dict[str, Any] = {**trips.SETTINGS, **data.get("drive", {})}
        self.marks: bool = bool(data.get("marks", True))  # julaften, nyttårsaften, morsdag og slikt
        self.cook: dict[str, Any] = {"on": False, "lead": 10, "sent": None, "again": None, **data.get("cook", {})}  # varsel til den som lager mat
        self.house: list[dict[str, Any]] = list(data.get("house", []))  # det huset følger med på
        self.control: dict[str, Any] = {**rooms.SETTINGS, **data.get("control", {})}  # Velgeren og Styring
        self.central: dict[str, Any] = {**central.SETTINGS, **data.get("central", {})}  # Hjemmesentral, for de voksne
        self.adult: dict[str, Any] = {**adults.SETTINGS, **data.get("adult", {})}  # om de voksne har oppgaver, og hvem
        self.adult_tasks: list[dict[str, Any]] = list(data.get("adult_tasks", []))
        self.tablets: list[dict[str, Any]] = list(data.get("tablets", []))  # skjermer med egen nøkkel. Bare avtrykket av nøkkelen, og aldri med i det tavla viser
        self.plans: list[dict[str, Any]] = list(data.get("plans", []))  # ukeplaner fra skolen. Sidene ligger som bilder ved siden av
        self.mealie: dict[str, Any] = mealie.load(data.get("mealie"))  # det som sist ble hentet fra Mealie
        self.from_mealie = False  # settes av hub.py, fra valget i Home Assistant
        self.country = "NO"  # settes av hub.py

    def dump(self) -> dict[str, Any]:
        return {k: getattr(self, k) for k in ("tablets", "adult", "adult_tasks", "dinners", "dinner_at", "dinner_days", "dishes", "recipes", "remember", "messages", "countdowns", "count", "places", "people", "free", "done", "shopping", "shop_for", "shop_from", "shop_sections", "bought", "aisles", "theme", "pages", "looks", "stops", "waste", "mail", "remind", "show", "schools", "red", "feed", "guide", "trips", "drivers", "drive", "marks", "cook", "house", "plans", "control", "central", "mealie")}

    # ---------- middag ----------
    # Middagene kommer fra familien selv, og fra Mealie når det er valgt. Alt som viser eller bruker en middag, går gjennom disse tre.
    def planned(self) -> dict[str, dict[str, Any]]:
        """Har Mealie en middag den dagen, gjelder den. Familiens eget valg står urørt, og navnet på det følger med som `own`."""
        if not self.from_mealie:
            return self.dinners
        theirs = {d: {**x, **({"own": self.dinners[d]["name"]} if d in self.dinners else {})} for d, x in mealie.dinners(self.mealie).items()}
        return {**self.dinners, **theirs}

    @property
    def menu(self) -> dict[str, dict[str, Any]]:
        return {**self.dishes, **self.mealie["dishes"]} if self.from_mealie else self.dishes

    @property
    def book(self) -> dict[str, dict[str, Any]]:
        return {**self.recipes, **self.mealie["recipes"]} if self.from_mealie else self.recipes

    def use_mealie(self, entry: str | None) -> None:
        """Et annet Mealie-oppsett har en annen plan, så den gamle vises ikke der."""
        self.from_mealie = entry is not None
        if entry and self.mealie["entry"] != entry:
            self.mealie = {**mealie.load(None), "entry": entry}

    def own_dinner(self, day: Any) -> None:
        """Dager med middag fra Mealie kan ikke endres her."""
        if self.from_mealie and day and as_day(day) in self.mealie["days"]:
            raise EngineError("fra_mealie", "Middagen byttes i Mealie.")

    def set_cook(self, day: Any, cook: Any) -> None:
        """Hvem som lager maten. Mealie har ikke noe felt for det, så det huskes her."""
        day, cook = as_day(day), clean(cook, 40)
        if not self.from_mealie or day not in self.mealie["days"]:
            if day in self.dinners:
                self.dinners[day]["cook"] = cook or None
        elif cook:
            self.mealie["cooks"][day] = cook
        else:
            self.mealie["cooks"].pop(day, None)

    @staticmethod
    def _meals(dinner: dict[str, Any]) -> list[tuple[str, str]]:
        """Rettene en middag består av. Fra Mealie kan det være flere på samme dag."""
        return [(x["dish"], x["name"]) for x in dinner.get("parts") or ([dinner] if dinner else [])]

    def _dish(self, name: str) -> dict[str, Any] | None:
        return next((d for d in self.dishes.values() if d["name"].casefold() == name.casefold()), None)

    def set_dinner(self, day: Any, name: Any, cook: Any = None) -> None:
        """Bestem middagen en dag. Tomt navn tar den bort. En ny rett huskes til neste gang."""
        day, name = as_day(day), clean(name)
        if not name:
            self.dinners.pop(day, None)
            return
        dish = self._dish(name) or self.save_dish(name, [])
        self.dinners[day] = {"dish": dish["id"], "name": dish["name"], "cook": clean(cook, 40) or None}

    def dinner_time(self, day: str, usual: str) -> str:
        return self.dinner_at.get(day) or self.dinner_days.get(str(date.fromisoformat(day).weekday())) or usual

    def set_dinner_time(self, day: Any, at: Any, weekly: bool, usual: str) -> None:
        """Middagen kan flyttes én dag, eller hver uke på samme ukedag, for eksempel når noen trener."""
        day, at = as_day(day), str(at or usual)
        if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", at):
            raise EngineError("ugyldig_tid", "Velg et klokkeslett.")
        week = str(date.fromisoformat(day).weekday())
        self.dinner_at.pop(day, None)
        self.dinner_days.pop(week, None)
        if at != usual:
            if weekly:
                self.dinner_days[week] = at
            else:
                self.dinner_at[day] = at

    def dish_minutes(self, dish: str | None) -> int | None:
        """Hvor lang tid retten tar. Det familien har rettet, gjelder foran det som sto i oppskriften."""
        return (self.menu.get(dish or "") or {}).get("minutes") or (self.book.get(dish or "") or {}).get("minutes")

    def set_minutes(self, dish: Any, minutes: Any) -> None:
        if (found := self.menu.get(str(dish))) is None:
            raise EngineError("ukjent_rett", "Fant ikke retten.")
        found["minutes"] = max(0, min(720, int(minutes or 0))) or None

    def save_dish(self, name: Any, items: Any, dish_id: Any = None) -> dict[str, Any]:
        name = clean(name)
        if not name:
            raise EngineError("mangler_navn", "Retten må ha et navn.")
        if not isinstance(items, list):
            raise EngineError("ugyldig", "Ugyldig vareliste.")
        same, dish = self._dish(name), self.dishes.get(str(dish_id)) if dish_id else None
        if dish and same and same is not dish:
            raise EngineError("finnes", f"{same['name']} finnes fra før.")
        dish = dish or same
        if dish is None:
            dish = {"id": secrets.token_hex(4)}
            self.dishes[dish["id"]] = dish
        if (old := dish.get("name")) and old != name:  # varene på handlelista følger med til det nye navnet
            self.shop_for = {k: [name if x == old else x for x in v] for k, v in self.shop_for.items()}
            self.shop_from = {k: {name if x == old else x: a for x, a in v.items()} for k, v in self.shop_from.items()}
        dish["name"] = name
        for dinner in self.dinners.values():  # får retten nytt navn, følger ukemenyen med
            if dinner["dish"] == dish["id"]:
                dinner["name"] = name
        dish["items"] = [x for x in (clean(i) for i in items[:MAX_ITEMS]) if x]
        return dish

    def delete_dish(self, dish_id: Any) -> None:
        self.dishes.pop(str(dish_id), None)
        self.recipes.pop(str(dish_id), None)

    # ---------- oppskrifter ----------
    def add_recipe(self, recipe: dict[str, Any], day: Any = None, dish_id: Any = None) -> dict[str, Any]:
        """Legg oppskriften på en rett. Retter familien har laget selv, blir ikke skrevet over uten at de er valgt."""
        day = as_day(day) if day else None
        url = recipe.get("url")
        dish = self.dishes.get(str(dish_id)) if dish_id else next((self.dishes[i] for i, r in self.recipes.items() if url and r["url"] == url and i in self.dishes), None)
        if dish is None:
            if len(self.recipes) >= MAX_RECIPES:
                raise EngineError("fullt", f"Det er plass til {MAX_RECIPES} oppskrifter. Slett en dere ikke bruker.")
            name = clean(recipe["name"], 80)
            if not name:
                raise EngineError("mangler_navn", "Retten må ha et navn.")
            known, tail, n = self._dish(name), f" ({recipe['site']})" if recipe.get("site") else " (2)", 2
            if known and not known["items"] and known["id"] not in self.recipes:
                dish = known
            while dish is None:
                if not self._dish(name):
                    dish = self.save_dish(name, [])
                else:
                    name, n = clean(recipe["name"], 60) + (tail if n == 2 else f" ({n})"), n + 1
        base = recipe["portions"]
        self.recipes[dish["id"]] = {k: recipe.get(k) for k in ("url", "site", "lines", "steps", "portions", "minutes")} | {"want": base or 1, "photo": None}
        dish["items"] = recipes.shopping(recipe["lines"])[:MAX_ITEMS]
        if day:
            self.dinners[day] = {"dish": dish["id"], "name": dish["name"], "cook": (self.dinners.get(day) or {}).get("cook")}
        return dish

    def _factor(self, recipe: dict[str, Any], want: int) -> float:
        return want / (recipe["portions"] or 1)

    def set_portions(self, dish_id: Any, want: Any) -> None:
        """Flere eller færre som skal spise. Varene i retten følger med, men det familien selv har endret, blir stående."""
        recipe, dish = self.book.get(str(dish_id)), self.menu.get(str(dish_id))
        if not recipe or not dish:
            raise EngineError("ukjent_rett", "Fant ikke oppskriften.")
        want = max(1, min(int(want), recipes.MAX_PORTIONS))
        before, after = (recipes.shopping(recipe["lines"], self._factor(recipe, w)) for w in (recipe["want"], want))
        swap = dict(zip(before, after, strict=True))
        dish["items"] = [swap.get(x, x) for x in dish["items"]]
        recipe["want"] = want

    def recipe_view(self, dish_id: Any) -> dict[str, Any] | None:
        recipe, dish = self.book.get(str(dish_id)), self.menu.get(str(dish_id))
        if not recipe or not dish:
            return None
        factor = self._factor(recipe, recipe["want"])
        return {**recipe, "id": dish["id"], "name": dish["name"], "lines": [{**x, "text": recipes.scale(x["text"], factor)} for x in recipe["lines"]]}

    def ingredients(self, first: Any, days: int) -> list[tuple[str, str, int]]:
        """Varene middagene trenger, hver med navnet på retten og hvilken dag det er."""
        start, out, planned = date.fromisoformat(as_day(first)), [], self.planned()
        for n in range(max(1, min(days, 14))):
            for ident, _ in self._meals(planned.get((start + timedelta(days=n)).isoformat()) or {}):
                dish = self.menu.get(ident, {})
                out += [(item, dish["name"], n) for item in dish.get("items", [])]
        return out

    # ---------- handleliste ----------
    # Lista ligger enten her eller i en liste i Home Assistant. Reglene er de samme: planen lages her, og den som eier lista, utfører den.
    def shop_plan(self, now: list[dict[str, Any]], wanted: list[tuple[Any, ...]], fill: bool = False) -> list[tuple[str, Any, str]]:
        """Hva som må gjøres for å få varene på lista. Står varen der, økes mengden. Med fill legges bare det som mangler til."""
        have: dict[str, tuple[Any, str, bool]] = {}
        for x in now:
            name, amount = groceries.parse(x["name"])
            if groceries.key(name) not in have or not x["done"]:
                have[groceries.key(name)] = (x["id"], amount, x["done"])
        new: dict[str, tuple[str, str]] = {}
        plan: list[tuple[str, Any, str]] = []
        self.shop_tidy(now)
        given: dict[str, dict[tuple[Any, ...], str]] = {}  # det hver rett legger til nå, samlet for hver gang den skal lages
        for raw, dish, *day in wanted:
            for part in groceries.split(clean(raw, 300)):
                name, amount = groceries.parse(part)
                k = groceries.key(name)
                if not k:
                    continue
                if dish:
                    self.shop_for[k] = sorted({*self.shop_for.get(k, []), dish})[:4]
                gave = given.setdefault(k, {})
                if k not in new and k in have and not have[k][2] and not self.shop_from.get(k) and self.shop_for.get(k, []) in ([], [dish]):
                    self.shop_from[k] = {"": [have[k][1]]}  # sto der før noen rett trengte den
                if k in new or k not in have or have[k][2] or (not fill and amount) or not dish:
                    gave[(dish, *day)] = groceries.add_amount(gave[(dish, *day)], amount) if (dish, *day) in gave else amount
                if k in new:
                    new[k] = (new[k][0], groceries.add_amount(new[k][1], amount))
                elif k not in have:
                    new[k] = (name, amount)
                elif have[k][2]:  # ligger i kurven fra sist: tas fram igjen
                    plan.append(("edit", have[k][0], groceries.text(name, groceries.whole(amount))))
                    plan.append(("done", have[k][0], ""))
                    have[k] = (have[k][0], amount, False)
                    self.shop_from.pop(k, None)
                elif not fill and amount:
                    have[k] = (have[k][0], groceries.add_amount(have[k][1], amount), False)
                    plan.append(("edit", have[k][0], groceries.text(name, groceries.whole(have[k][1]))))
        for k, gave in given.items():
            for (dish, *_), amount in gave.items():
                self.shop_from.setdefault(k, {}).setdefault(dish, []).append(amount)
        return plan + [("add", None, groceries.text(n, groceries.whole(a))) for n, a in new.values()]

    def shop_tidy(self, now: list[dict[str, Any]]) -> None:
        """Glem hvor varene kom fra når de ikke står på lista lenger."""
        names = {groceries.key(groceries.parse(x["name"])[0]) for x in now}
        self.shop_for = {k: v for k, v in self.shop_for.items() if k in names}
        self.shop_from = {k: v for k, v in self.shop_from.items() if k in names}

    def shop_renamed(self, old: str, new: str) -> None:
        a, b = (groceries.key(groceries.parse(x)[0]) for x in (old, new))
        if a != b:
            for kept in (self.shop_for, self.shop_from):
                if a in kept:
                    kept.setdefault(b, kept.pop(a))  # type: ignore[attr-defined]

    def _shop_left(self, now: list[dict[str, Any]], dishes: list[str], today: str) -> list[dict[str, Any]]:
        """Varene som kom på lista for retter som ikke skal lages likevel. Det andre retter trenger, eller som sto der fra før, er ikke valgt."""
        times: dict[str, int] = {}
        needs: dict[str, dict[str, list[str]]] = {}
        last = (date.fromisoformat(today) + timedelta(days=14)).isoformat()
        for ident, name in [x for day, dinner in sorted(self.planned().items()) if today <= day <= last for x in self._meals(dinner)]:
            times[name] = times.get(name, 0) + 1
            for item in self.menu.get(ident, {}).get("items", []):
                for part in groceries.split(item):
                    what, much = groceries.parse(part)
                    needs.setdefault(groceries.key(what), {}).setdefault(name, []).append(much)
        rows = []
        for x in now:
            name, amount = groceries.parse(x["name"])
            k = groceries.key(name)
            known, came = self.shop_for.get(k, []), self.shop_from.get(k, {})
            mine = [d for d in dishes if d in known or d in came]
            if x["done"] or not mine:
                continue
            after = {d: a[:times.get(d, 0)] if d in dishes else a for d, a in came.items()}
            after = {d: a for d, a in after.items() if a}
            others = list(dict.fromkeys(d for d in (*known, *came, *needs.get(k, {})) if d and (d not in dishes or times.get(d))))
            total, left = (self._shop_total(c) for c in (came, after))
            if (after == came or left == amount) and all(times.get(d) for d in mine):
                continue  # retten skal fortsatt lages en annen dag
            row = {"id": x["id"], "name": name, "amount": amount, "icon": groceries.place(name)[1], "for": mine, "others": others, "own": "" in came, "to": None, "chosen": False, "key": k, "after": after}
            if not others and not row["own"]:
                row["chosen"] = True
            elif after and total == amount and left != amount and all(d in after for d in others):  # mengden kan settes ned til det de andre trenger
                row.update(to=left, chosen=True)
            elif not after and not row["own"] and all(d in needs.get(k, {}) for d in others):  # retten som kom i stedet, trenger det samme, men kanskje en annen mengde
                wish = {d: needs[k][d] for d in others}
                much = self._shop_total(wish)
                if much and amount and "+" not in much and much != amount and re.sub(r"[\d,]+", "", much) == re.sub(r"[\d,]+", "", amount):
                    row.update(to=much, chosen=True, after=wish)
            rows.append(row)
        return rows

    @staticmethod
    def _shop_total(came: dict[str, list[str]]) -> str:
        amounts = [a for given in came.values() for a in given]
        total = amounts[0] if amounts else ""
        for a in amounts[1:]:
            total = groceries.add_amount(total, a)
        return groceries.whole(total)

    def shop_left(self, now: list[dict[str, Any]], dishes: Any, today: str) -> list[dict[str, Any]]:
        rows = self._shop_left(now, [clean(d) for d in dishes[:14]] if isinstance(dishes, list) else [], today)
        return [{k: v for k, v in r.items() if k not in ("key", "after")} for r in rows]

    def shop_release(self, now: list[dict[str, Any]], dishes: Any, idents: Any, today: str) -> tuple[list[tuple[str, Any, str]], list[Any]]:
        """Ta bort varene familien valgte, og sett ned mengden der andre retter trenger resten. Det som blir stående, hører ikke til retten lenger."""
        plan: list[tuple[str, Any, str]] = []
        gone: list[Any] = []
        dishes = [clean(d) for d in dishes[:14]] if isinstance(dishes, list) else []
        for r in self._shop_left(now, dishes, today):
            k = r["key"]
            if r["id"] in (idents or []) and r["to"] is None:
                gone.append(r["id"])
                self.shop_for.pop(k, None)
                self.shop_from.pop(k, None)
                continue
            if r["id"] in (idents or []):
                plan.append(("edit", r["id"], groceries.text(r["name"], r["to"])))
                self.shop_from[k] = r["after"]
            else:
                self.shop_from[k] = {"": [r["amount"]]}
            self.shop_for[k] = r["others"][:4]
        return plan, gone

    def shop_apply(self, plan: list[tuple[str, Any, str]]) -> None:
        """Utfør planen på tavlas egen liste."""
        for what, ident, text in plan:
            if what == "add" and len(self.shopping) < 300:
                self.shopping.append({"id": secrets.token_hex(4), "name": text, "done": False})
            for x in self.shopping:
                if x["id"] == ident:
                    x.update({"name": text} if what == "edit" else {"done": False})

    def shop_done(self, ident: str, done: bool) -> None:
        for x in self.shopping:
            if x["id"] == ident:
                x["done"] = done

    def shop_remove(self, idents: list[str]) -> None:
        self.shopping = [x for x in self.shopping if x["id"] not in idents]

    def shop_bought(self, name: str, back: bool = False) -> None:
        """Husk hvor ofte noe kjøpes, så det kan foreslås."""
        name = groceries.parse(name)[0]
        n = self.bought.get(name, 0) + (-1 if back else 1)
        if n > 0:
            self.bought[name] = n
        else:
            self.bought.pop(name, None)
        if len(self.bought) > 400:
            del self.bought[min(self.bought, key=lambda k: self.bought[k])]

    def shop_place(self, name: str, section: Any) -> None:
        """Familien flytter en vare til en annen avdeling. Det huskes."""
        if section in groceries.SECTIONS:
            self.shop_sections[groceries.key(name)] = section

    def shop_order(self, order: Any) -> None:
        known = [s for s in order or [] if s in groceries.SECTIONS]
        self.aisles = [*dict.fromkeys(known), *(s for s in groceries.SECTIONS if s not in known)]

    def shop_view(self, now: list[dict[str, Any]]) -> dict[str, Any]:
        items = []
        for x in now:
            name, amount = groceries.parse(x["name"])
            section, icon = groceries.place(name)
            section = self.shop_sections.get(groceries.key(name), section)
            items.append({"id": x["id"], "name": name, "amount": amount, "done": x["done"], "section": section, "icon": icon, "for": [] if x["done"] else self.shop_for.get(groceries.key(name), [])})
        names = {groceries.key(x["name"]) for x in items if not x["done"]}
        often = [n for n in sorted(self.bought, key=lambda n: -self.bought[n]) if groceries.key(n) not in names][:18]
        order = self.aisles or list(groceries.SECTIONS)
        return {"shopping": items, "aisles": [{"id": s, "name": groceries.SECTIONS[s][0], "icon": groceries.SECTIONS[s][1]} for s in order],
                "often": [{"name": n, "icon": groceries.place(n)[1]} for n in often]}

    # ---------- beskjeder ----------
    def add_message(self, now: datetime, text: Any, who: Any, days: int = 1) -> dict[str, Any]:
        """Beskjeden står til midnatt. Med to dager står den ut morgendagen."""
        text = clean(text, 200)
        if not text:
            raise EngineError("mangler_tekst", "Skriv en beskjed først.")
        end = datetime.combine(now.date() + timedelta(days=max(1, min(int(days), 30))), time(), now.tzinfo)
        self.messages.append({"id": secrets.token_hex(4), "text": text, "who": clean(who, 40) or None, "ts": now.isoformat(), "until": end.isoformat()})
        del self.messages[:-20]
        return self.messages[-1]

    def remove_message(self, ident: Any) -> None:
        self.messages = [m for m in self.messages if m["id"] != ident]

    # ---------- familien ----------
    def save_person(self, body: dict[str, Any]) -> dict[str, Any]:
        name = clean(body.get("name"), 24)
        if not name:
            raise EngineError("mangler_navn", "Skriv et navn.")
        person = next((p for p in self.people if p["id"] == body.get("id")), None)
        if any(p["name"].casefold() == name.casefold() and p is not person for p in self.people):
            raise EngineError("navn_brukt", f"Det finnes allerede en som heter {name}.")
        if person is None:
            if len(self.people) >= MAX_PEOPLE:
                raise EngineError("fullt", f"Det er plass til {MAX_PEOPLE} personer.")
            person = {"id": secrets.token_hex(4)}
            self.people.append(person)
        person["name"] = name
        if body.get("avatar") in AVATARS:
            person["avatar"] = body["avatar"]
        if re.fullmatch(r"#[0-9a-f]{6}", str(body.get("color", ""))):
            person["color"] = body["color"]
        used = [p.get(k) for k in ("avatar", "color") for p in self.people if p is not person]
        person.setdefault("avatar", next((a for a in AVATARS if a not in used), AVATARS[0]))
        person.setdefault("color", next((c for c in COLORS if c not in used), COLORS[0]))
        if isinstance(body.get("calendars"), list):
            person["calendars"] = [c for c in body["calendars"] if re.fullmatch(r"calendar\.\w+", str(c))][:20]
        if "tracker" in body:
            person["tracker"] = body["tracker"] if re.fullmatch(r"person\.\w+", str(body["tracker"])) else None
        if "phone" in body:
            person["phone"] = body["phone"] if re.fullmatch(r"\w{1,120}", str(body["phone"] or "")) else None
        if "school" in body:
            person["school"] = self._school(body["school"])
            place = body.get("place") or {}
            kind = place.get("kind") if place.get("kind") in PLACES else "barneskole"
            person["place"] = {"kind": kind, "name": clean(place.get("name"), 40) or None} if person["school"] else None
        return person

    @staticmethod
    def _school(value: Any) -> dict[str, list[str]] | None:
        """Tiden per ukedag, for eksempel {"0": ["08:30", "14:00"]}. Et tredje klokkeslett er når SFO slutter. Tomt betyr ikke skole eller barnehage."""
        out = {}
        for day, hours in (value or {}).items():
            try:
                hours = [time.fromisoformat(str(x)).strftime("%H:%M") for x in hours]
            except ValueError as err:
                raise EngineError("ugyldig_tid", "Sjekk skoletidene.") from err
            if str(day) not in "01234" or len(hours) not in (2, 3) or hours != sorted(set(hours)):
                raise EngineError("ugyldig_tid", "Dagen må slutte etter at den begynner, og SFO etter skolen.")
            out[str(day)] = hours
        return out or None

    def set_stay(self, name: str, body: dict[str, Any], today: date) -> None:
        person = next((p for p in self.people if p["id"] == body.get("id")), None)
        if person is None:
            raise EngineError("ukjent_person", "Ukjent person.")
        old = person.get("stay")
        person["stay"] = stay.read(body, old) if name == "stay" else stay.add_swap(old, body, today) if name == "stay/swap" else stay.drop_swap(old, body.get("swap"))

    def delete_person(self, ident: Any) -> None:
        self.people = [p for p in self.people if p["id"] != ident]
        self.remember = [r for r in self.remember if r.get("person") != ident]
        self.adult_tasks = adults.forget(self.adult_tasks, str(ident))
        house.forget(self.house, str(ident))
        for f in [f for f in self.free if ident in f["people"]]:
            f["people"].remove(ident)
            if not f["people"]:  # tom liste ville betydd alle
                self.free.remove(f)
        for s in self.schools:
            s["people"] = [i for i in s["people"] if i != ident]
        trips.forget_person(self, str(ident))
        self.plans = [p for p in self.plans if p["person"] != ident]

    # ---------- ukeplaner ----------
    def save_plan(self, person: Any, week: Any, pages: int, today: date, month: Any = None) -> dict[str, Any]:
        """Én plan for hvert barn og hver uke eller måned. Uten noen av dem gjelder den hver uke, som en timeplan. En ny tar plassen til den gamle."""
        if not any(p["id"] == person for p in self.people):
            raise EngineError("ukjent_person", "Ukjent person.")
        if not 1 <= pages <= MAX_PAGES:
            raise EngineError("for_mange_sider", f"En plan kan ha opptil {MAX_PAGES} sider.")
        if month:  # barnehagen gir gjerne ut én plan for hele måneden
            day = date.fromisoformat(as_day(f"{month}-01"))
            if not 0 <= (day.year - today.year) * 12 + day.month - today.month <= 2:
                raise EngineError("ugyldig_dag", "Ukjent måned.")
            week, month = None, day.isoformat()[:7]
        elif week:
            day = date.fromisoformat(as_day(week))
            week = (day - timedelta(days=day.weekday())).isoformat()
            if abs((day - today).days) > 60:
                raise EngineError("ugyldig_dag", "Ukjent uke.")
        self.plans = [p for p in self.plans if (p["person"], p["week"], p.get("month")) != (person, week or None, month or None)]
        if len(self.plans) >= MAX_PLANS:
            raise EngineError("fullt", f"Det er plass til {MAX_PLANS} planer. Slett en dere ikke bruker.")
        plan = {"id": secrets.token_hex(6), "person": person, "week": week or None, "month": month or None, "pages": pages}
        self.plans.append(plan)
        return plan

    def delete_plan(self, ident: Any) -> None:
        self.plans = [p for p in self.plans if p["id"] != ident]

    def tidy_plans(self, today: date) -> None:
        """En plan er ute av bruk når uka eller måneden er over."""
        monday, month = (today - timedelta(days=today.weekday())).isoformat(), today.isoformat()[:7]
        self.plans = [p for p in self.plans if (p["week"] or monday) >= monday and (p.get("month") or month) >= month]

    # ---------- ferie og fri ----------
    def add_free(self, name: Any, first: Any, last: Any, people: Any = None, source: str = "egen") -> dict[str, Any] | None:
        """Tom liste over personer betyr alle som går på skole. Barnehagen har egne dager, og må velges for seg."""
        name, first = clean(name) or "Fri", as_day(first)
        last = as_day(last) if last else first
        if last < first:
            raise EngineError("ugyldig_dag", "Siste dag må være etter første dag.")
        known = {p["id"] for p in self.people}
        who = [i for i in (people or []) if i in known]
        same = next((f for f in self.free if (f["name"], f["first"], f["last"], f["source"]) == (name, first, last, source) and f["people"] and who), None)
        if same:  # samme fri for flere barn blir én linje
            if set(who) <= set(same["people"]):
                return None
            same["people"] += [i for i in who if i not in same["people"]]
            return same
        if any(f["first"] == first and f["last"] == last and f["people"] == who for f in self.free):
            return None
        item = {"id": secrets.token_hex(4), "name": name, "first": first, "last": last, "people": who, "source": source}
        self.free.append(item)
        self.free.sort(key=lambda f: f["first"])
        return item

    def delete_free(self, ident: Any) -> None:
        self.free = [f for f in self.free if f["id"] != ident]

    def off(self, day: date, person: str) -> str | None:
        """Navnet på fridagen, hvis personen har fri den dagen."""
        d, kinder = day.isoformat(), self._kind(person) == "barnehage"
        return next((f["name"] for f in self.free if f["first"] <= d <= f["last"] and (person in f["people"] or (not f["people"] and not kinder))), None)

    def _same_as_red(self, day: date, person: str, red: str) -> bool:
        """Skoleruta har ofte med de røde dagene. De skal ikke stå to ganger."""
        from .doubles import day_key
        d, name = day.isoformat(), self.off(day, person)
        f = next((f for f in self.free if f["name"] == name and f["first"] <= d <= f["last"]), None)
        return bool(f) and (f["first"] == f["last"] or day_key(name or "") == day_key(red))

    def free_without_red(self) -> list[dict[str, Any]]:
        """Fridagene, uten dem som bare er en rød dag. Skoleruta har dem ofte med."""
        return [f for f in self.free if f["first"] != f["last"] or not self.public(date.fromisoformat(f["first"]))]

    def public(self, day: date) -> str | None:
        """Navnet på den røde dagen. Da er både skole og barnehage stengt."""
        from .school import OWN, public_holidays
        return public_holidays(day.year, self.country).get(day.isoformat()) if self.country in OWN else self.red.get(day.isoformat())

    def marked(self, day: date) -> str | None:
        from .school import marked_days
        return marked_days(day.year, self.country).get(day.isoformat())

    # ---------- neste skolerute ----------
    def remember_school(self, source: Any, people: list[str], items: Any) -> None:
        """Husk hvor ruta kom fra og hva familien har sett, så bare nye perioder foreslås."""
        from .school import period
        if not isinstance(source, dict) or source.get("kind") not in ("kommune", "fylke", "land"):
            return
        kind, place, label = source["kind"], clean(source.get("place"), 60), clean(source.get("label") or source.get("place"), 60)
        old = next((s for s in self.schools if (s["kind"], s["place"]) == (kind, place)), None)
        if old is None:
            old = {"id": secrets.token_hex(4), "kind": kind, "place": place, "label": label, "people": [], "seen": [], "offer": []}
            self.schools = [*self.schools, old][-8:]
        known = {p["id"] for p in self.people}
        old["people"] = [i for i in dict.fromkeys([*old["people"], *people]) if i in known]
        old["seen"] = list(dict.fromkeys([*old["seen"], *(period(x) for x in items or [] if isinstance(x, dict))]))[-200:]
        old["offer"] = [x for x in old["offer"] if period(x) not in old["seen"]]

    def offer_school(self, ident: str, items: list[dict[str, Any]]) -> bool:
        """Nye perioder fra kilden. Sant hvis det er noe foreldrene ikke har fått beskjed om."""
        from .school import period
        s = next((x for x in self.schools if x["id"] == ident), None)
        if s is None or not s["people"]:
            return False

        def has(x: dict[str, Any]) -> bool:
            return all(any(f["first"] <= x["first"] and f["last"] >= x["last"] and (i in f["people"] or not f["people"]) for f in self.free) for i in s["people"])
        before = {period(x) for x in s["offer"]}
        s["offer"] = [{"name": clean(x["name"]), "first": x["first"], "last": x["last"]} for x in items if period(x) not in s["seen"] and not has(x)]
        return bool({period(x) for x in s["offer"]} - before)

    def answer_school(self, ident: Any, yes: bool) -> int:
        from .school import period
        s = next((x for x in self.schools if x["id"] == ident), None)
        if s is None:
            return 0
        n = sum(self.add_free(x["name"], x["first"], x["last"], s["people"], "skolerute") is not None for x in s["offer"]) if yes else 0
        s["seen"], s["offer"] = [*s["seen"], *(period(x) for x in s["offer"])][-200:], []
        return n

    def forget_school(self, ident: Any) -> None:
        self.schools = [s for s in self.schools if s["id"] != ident]

    def set_feed(self, body: dict[str, Any]) -> None:
        from .feed import PARTS
        parts = [p for p in PARTS if p in (body.get("parts") if isinstance(body.get("parts"), list) else self.feed["parts"])]
        if body.get("new") or (body.get("on") and not self.feed["token"]):
            self.feed["token"] = secrets.token_urlsafe(32)
        self.feed.update(on=bool(body.get("on")), parts=parts)
        if not self.feed["on"]:
            self.feed["token"] = None  # en gammel lenke skal aldri virke igjen

    def set_guide(self, body: dict[str, Any]) -> None:
        if "hidden" in body:
            self.guide["hidden"] = bool(body["hidden"])
        if body.get("skip"):
            self.guide["skipped"] = sorted({*self.guide["skipped"], str(body["skip"])[:20]})

    def _kind(self, person: str) -> str | None:
        p = next((p for p in self.people if p["id"] == person), None)
        return ((p.get("place") or {}).get("kind") or "barneskole") if p and p.get("school") else None

    def school_events(self, first: date, days: int, tz: Any) -> list[dict[str, Any]]:
        """Skoletid og fri som avtaler. På fridager faller skolen bort av seg selv."""
        out = []
        pupils = [p for p in self.people if p.get("school")]
        for n in range(days):
            day = first + timedelta(days=n)
            free: dict[str, list[str]] = {}
            red = self.public(day)
            if red:
                out.append({"id": f"rod-{day}", "title": red, "all_day": True, "people": [p["id"] for p in self.people], "start": day.isoformat(),
                            "end": (day + timedelta(days=1)).isoformat(), "free": True, "red": True})
            if self.marks and (mark := self.marked(day)) and not (red and doubles_key(mark) == doubles_key(red)):
                out.append({"id": f"merk-{day}", "title": mark, "all_day": True, "people": [p["id"] for p in self.people], "start": day.isoformat(),
                            "end": (day + timedelta(days=1)).isoformat(), "mark": True})
            for p in self.people:  # byttedagene, for barn med to hjem
                if not p.get("stay") or not stay.here(p, day):
                    continue
                before, after = (stay.here(p, day + timedelta(days=n)) for n in (-1, 1))
                if before != after:
                    out.append({"id": f"bytte-{p['id']}-{day}", "title": f"{p['name']} kommer hit" if after else f"{p['name']} drar herfra", "all_day": True, "people": [p["id"]],
                                "start": day.isoformat(), "end": (day + timedelta(days=1)).isoformat(), "mark": True, "swap": True})
            for p in pupils:
                if not stay.here(p, day):
                    continue
                name, hours = self.off(day, p["id"]), p["school"].get(str(day.weekday()))
                if name:
                    if not (red and self._same_as_red(day, p["id"], red)):
                        free.setdefault(name, []).append(p["id"])
                elif hours and not red:
                    at = [datetime.combine(day, time.fromisoformat(h), tz).isoformat() for h in hours]
                    base = {"all_day": False, "people": [p["id"]], "school": True, "place": (p.get("place") or {}).get("name")}
                    out.append({**base, "id": f"skole-{p['id']}-{day}", "title": PLACES[self._kind(p["id"])], "start": at[0], "end": at[1]})
                    if len(at) > 2:
                        out.append({**base, "id": f"sfo-{p['id']}-{day}", "title": "SFO", "start": at[1], "end": at[2]})
            if day.weekday() < 5:
                for name, who in free.items():
                    out.append({"id": f"fri-{day}-{name}", "title": name, "all_day": True, "people": who, "start": day.isoformat(),
                                "end": (day + timedelta(days=1)).isoformat(), "free": True})
        return out

    # ---------- huskelista ----------
    def save_remember(self, body: dict[str, Any]) -> None:
        text = clean(body.get("text"))
        if not text:
            raise EngineError("mangler_tekst", "Skriv hva som skal huskes.")
        days = sorted({int(d) for d in body.get("days") or [] if str(d) in "0123456" and str(d)})
        item = {"text": text, "person": body.get("person") if any(p["id"] == body.get("person") for p in self.people) else None,
                "days": days, "date": None if days else as_day(body.get("date"))}
        old = next((r for r in self.remember if r["id"] == body.get("id")), None)
        if old:
            old.update(item)
        elif len(self.remember) >= 200:
            raise EngineError("fullt", "Huskelista er full.")
        else:
            self.remember.append({"id": secrets.token_hex(4), **item})

    def delete_remember(self, ident: Any) -> None:
        self.remember = [r for r in self.remember if r["id"] != ident]

    def tick(self, day: Any, ident: Any, on: Any) -> None:
        day = as_day(day)
        ids = [i for i in self.done.get(day, []) if i != ident]
        self.done[day] = [*ids, str(ident)] if on else ids

    # ---------- det tavla viser ----------
    def pack(self, day: date) -> list[dict[str, Any]]:
        """Det som skal huskes en dag. Det som gjelder hver uke, hoppes over når personen har fri. 0 er mandag."""
        done = self.done.get(day.isoformat(), [])
        return [{"id": r["id"], "person": r["person"], "text": r["text"], "done": r["id"] in done} for r in self.remember
                if r["date"] == day.isoformat() or (day.weekday() in r["days"] and not (r["person"] and (self.off(day, r["person"]) or stay.gone(self.people, [r["person"]], day, time(7)))))]

    def add_countdown(self, name: Any, day: Any, today: date) -> str:
        """Gir dagen det telles ned til. Har dagen vært, som en fødselsdag med årstallet fra i år, er det neste gang som gjelder."""
        if not clean(name):
            raise EngineError("mangler_navn", "Skriv hva dere gleder dere til.")
        when, year = as_day(day), today.year
        while when < today.isoformat():
            try:
                when = date.fromisoformat(as_day(day)).replace(year=year).isoformat()
            except ValueError:  # 29. februar
                when = f"{year}-02-28"
            year += 1
        self.countdowns.append({"id": secrets.token_hex(4), "name": clean(name), "date": when})
        return when

    def delete_countdown(self, ident: Any) -> None:
        """Egne slettes. En ferie telles bare ikke ned til lenger: fridagene står."""
        if any(c["id"] == ident for c in self.countdowns):
            self.countdowns = [c for c in self.countdowns if c["id"] != ident]
        elif str(ident) in {self._holiday(f) for f in self.free}:
            self.count["hidden"] = sorted({*self.count["hidden"], str(ident)})

    def set_count(self, auto: Any = None) -> None:
        """Slå nedtellingen til feriene av eller på, eller vis alle de skjulte igjen."""
        if auto is None:
            self.count["hidden"] = []
        else:
            self.count["auto"] = bool(auto)

    @staticmethod
    def _holiday(f: dict[str, Any]) -> str:
        return f"{f['first']} {f['name']}"  # den samme også når skoleruta hentes på nytt

    def count_view(self, today: date) -> dict[str, Any]:
        coming = {self._holiday(f) for f in self.free if f["first"] > today.isoformat()}
        return {"auto": self.count["auto"], "hidden": len(coming & set(self.count["hidden"]))}

    def next_up(self, today: date) -> list[dict[str, Any]]:
        """Nedtelling til det familien har lagt inn, og til neste ferie på minst tre dager."""
        items = [dict(c) for c in self.countdowns]
        holidays = {self._holiday(f): f for f in self.free if (date.fromisoformat(f["last"]) - date.fromisoformat(f["first"])).days >= 2}
        items += [{"id": k, "name": f["name"], "date": f["first"], "free": True} for k, f in holidays.items() if self.count["auto"] and k not in self.count["hidden"]]
        out = [{**c, "days": (date.fromisoformat(c["date"]) - today).days} for c in items]
        return sorted((c for c in out if c["days"] >= (1 if c.get("free") else 0)), key=lambda c: c["days"])

    def view(self, now: datetime) -> dict[str, Any]:
        today = now.date()
        old = (today - timedelta(days=60)).isoformat()
        self.dinners = {d: v for d, v in self.dinners.items() if d >= old}
        self.dinner_at = {d: v for d, v in self.dinner_at.items() if d >= old}
        self.done = {d: v for d, v in self.done.items() if d >= (today - timedelta(days=7)).isoformat()}
        self.remember = [r for r in self.remember if not r["date"] or r["date"] >= today.isoformat()]
        self.free = [f for f in self.free if f["last"] >= old]
        self.countdowns = [c for c in self.countdowns if c["date"] >= today.isoformat()]
        self.count["hidden"] = [k for k in self.count["hidden"] if k[:10] >= old]
        trips.prune(self, today)
        self.adult_tasks = adults.tidy(self.adult_tasks, today)
        self.tidy_plans(today)
        planned = self.planned()
        used = {ident for dinner in planned.values() for ident, _ in self._meals(dinner)}
        theirs = self.mealie["dishes"] if self.from_mealie else {}
        shown = [d for d in self.menu.values() if d["id"] not in theirs or d["id"] in used]  # egne retter alltid, fra Mealie bare det som står i planen
        return {
            "plans": sorted(self.plans, key=lambda p: (0, p["week"]) if p["week"] else (1, p["month"]) if p.get("month") else (2, "")),
            **trips.view(self),
            "dinners": planned, "mealie": {"ok": self.mealie["ok"], "at": self.mealie["at"]} if self.from_mealie else None, "dinner_at": self.dinner_at, "dinner_days": self.dinner_days,
            "dishes": [{**d, **({"mealie": True} if d["id"] in theirs else {}), "minutes": self.dish_minutes(d["id"]), "recipe": {k: r[k] for k in ("want", "portions", "minutes", "site", "photo")} if (r := self.book.get(d["id"])) else None}
                       for d in sorted(shown, key=lambda d: d["name"].casefold())],
            "pack": {(today + timedelta(days=n)).isoformat(): self.pack(today + timedelta(days=n)) for n in (0, 1)},
            "remember": self.remember,
            "adult": adults.view(self.adult_tasks, self.adult, self.people, today, house.for_adults(self.house, adults.cards(self.adult, self.people), today)),
            "messages": [m for m in self.messages if datetime.fromisoformat(m["until"]) > now],
            "countdowns": self.next_up(today),
            "free": [f for f in self.free if f["last"] >= today.isoformat()],
            "theme": self.theme,
            "show": self.show,
            "control": {"on": self.control["on"], "back": self.control["back"]}, "central": {k: self.central[k] for k in ("on", "pin", "camera", "chooser")},
        }

    # ---------- holdeplasser og avfall ----------
    def save_stop(self, body: dict[str, Any], source: str) -> dict[str, Any]:
        from .transport import MAX_ROUTES, MAX_STOPS
        old = next((s for s in self.stops if s["id"] == body.get("id")), None)
        stop, name = str(body.get("stop") or "")[:200], clean(body.get("name"), 60)
        if not stop or not name:
            raise EngineError("mangler_navn", "Søk opp holdeplassen først.")
        if old is None and len(self.stops) >= MAX_STOPS:
            raise EngineError("for_mange", f"Det er plass til {MAX_STOPS} holdeplasser.")
        try:
            walk = max(0, min(60, int(body.get("walk") or 0)))
        except (TypeError, ValueError):
            walk = 0
        new = {"id": old["id"] if old else secrets.token_hex(4), "source": old["source"] if old else source, "stop": stop, "name": name, "walk": walk,
               "routes": [str(r)[:200] for r in (body.get("routes") or [])[:MAX_ROUTES]]}
        self.stops = [new if s is old else s for s in self.stops] if old else [*self.stops, new]
        return new

    def delete_stop(self, ident: Any) -> None:
        self.stops = [s for s in self.stops if s["id"] != ident]

    def save_waste_plan(self, body: dict[str, Any]) -> None:
        from .waste import MAX_PLANS, read_plan
        plan, plans = read_plan(body), self.waste["plans"]
        if body.get("id"):
            self.waste["plans"] = [{"id": p["id"], **plan} if p["id"] == body["id"] else p for p in plans]
        elif len(plans) >= MAX_PLANS:
            raise EngineError("for_mange", "Det er ikke plass til flere.")
        else:
            plans.append({"id": secrets.token_hex(4), **plan})

    def delete_waste_plan(self, ident: Any) -> None:
        self.waste["plans"] = [p for p in self.waste["plans"] if p["id"] != ident]

    def waste_color(self, kind: Any, color: Any) -> None:
        from .waste import KINDS
        if kind not in KINDS or not re.fullmatch(r"#[0-9a-f]{6}", str(color)):
            raise EngineError("ukjent_farge", "Ukjent farge.")
        self.waste["colors"][kind] = color

    # ---------- varsel om tømming, og bilder når ingen bruker tavla ----------
    @staticmethod
    def _clock(value: Any) -> str:
        try:
            return time.fromisoformat(str(value)).strftime("%H:%M")
        except ValueError as err:
            raise EngineError("ugyldig_tid", "Sjekk klokkeslettet.") from err

    def set_remind(self, body: dict[str, Any]) -> None:
        self.remind = {"on": bool(body.get("on")), "time": self._clock(body.get("time") or "19:00"), "sent": self.remind["sent"]}

    def remind_due(self, now: datetime) -> bool:
        """Skal varselet gå nå? Har Home Assistant vært nede, kan det komme inntil tre timer for sent, men aldri to ganger."""
        if not self.remind["on"] or self.remind["sent"] == now.date().isoformat():
            return False
        at = datetime.combine(now.date(), time.fromisoformat(self.remind["time"]), now.tzinfo)
        return at <= now < at + timedelta(hours=3)

    def set_show(self, body: dict[str, Any]) -> None:
        try:
            after, every = max(1, min(120, int(body.get("after") or 5))), max(5, min(3600, int(body.get("every") or 20)))
        except (TypeError, ValueError) as err:
            raise EngineError("ugyldig_tid", "Sjekk tiden.") from err
        self.show = {"on": bool(body.get("on")), "after": after, "every": every, "night": bool(body.get("night")), "from": self._clock(body.get("from") or "23:00"), "to": self._clock(body.get("to") or "06:00")}

    def set_theme(self, name: Any) -> None:
        if name not in THEMES:
            raise EngineError("ukjent_tema", "Ukjent utseende.")
        self.theme = name

    def look(self, board_on: bool, kid: str | None = None) -> str:
        """Utseendet på barnas sider og foreldresiden. Tomt er det enkle. De som hadde sidene fra før uten tavle, beholder det til de velger noe annet."""
        if not (board_on if self.pages is None else self.pages):
            return ""
        return self.looks.get(kid or "", self.theme)

    def set_look(self, name: Any) -> None:
        if name:
            self.set_theme(name)
        self.pages = bool(name)

    def set_kid_look(self, kid: str, name: Any) -> None:
        if name and name not in THEMES:
            raise EngineError("ukjent_tema", "Ukjent utseende.")
        self.looks = {**{k: v for k, v in self.looks.items() if k != kid}, **({kid: name} if name else {})}
