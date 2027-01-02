#!/usr/bin/env python3
"""Prøv sidene uten Home Assistant, med en oppdiktet familie.

    python3 tools/demo.py          åpne http://127.0.0.1:8099/
    python3 tools/demo.py --nett   åpent for nettbrett og telefoner på samme nett
    python3 tools/demo.py --mork   familietavla i kveldsdrakt
    python3 tools/demo.py --kl=20:30   begynn på et annet klokkeslett
    python3 tools/demo.py --sprak=en --land=US --valuta=USD   på engelsk, slik det blir i USA
    python3 tools/demo.py --folk=6     flere i familien (4 til 8)

Bruker den ekte regelmotoren og de ekte sidene. Ingenting lagres. PIN er 2468.
"""
from __future__ import annotations

import base64
import importlib
import importlib.util
import json
import secrets
import time
import urllib.error
import urllib.request
import sys
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
spec = importlib.util.spec_from_file_location("engine", ROOT / "engine.py")
engine = importlib.util.module_from_spec(spec)
sys.modules["engine"] = engine
spec.loader.exec_module(engine)

package = type(sys)("fo")  # board.py henter feilklassen fra engine.py
package.__path__ = [str(ROOT)]
sys.modules["fo"], sys.modules["fo.engine"] = package, engine
board = importlib.import_module("fo.board")
sys.path.insert(0, str(Path(__file__).parent))
import demo_board  # noqa: E402

school, transport, waste, doubles, trips, recipes, house, mail, stay, places, rooms, central, adults, tablets = (importlib.import_module(f"fo.{n}") for n in ("school", "transport", "waste", "doubles", "trips", "recipes", "house", "mail", "stay", "places", "rooms", "central", "adults", "tablets"))
language = importlib.import_module("fo.language")
TRIPS = demo_board.departures

OSLO = ZoneInfo("Europe/Oslo")
NOW = datetime(2026, 9, 17, 16, 20, tzinfo=OSLO)  # en vanlig torsdag
for _arg in sys.argv[1:]:
    if _arg.startswith("--kl="):  # begynn på et annet klokkeslett
        NOW = NOW.replace(hour=int(_arg[5:7]), minute=int(_arg[8:10]))
START = datetime.now(OSLO)
SET = {"lang": "nb", "country": "NO", "currency": "NOK", "version": "demo"}
for _arg in sys.argv[1:]:
    for _k, _v in (("--sprak=", "lang"), ("--land=", "country"), ("--valuta=", "currency")):
        if _arg.startswith(_k):
            SET[_v] = _arg[len(_k):]
TR = language.Translator(SET["lang"], SET["currency"], SET["country"])
START_AMOUNTS = {**language.start_amounts(SET["currency"]), "money_day_cap": 5, "money_week_cap": 25} if language.start_amounts(SET["currency"]) else {}  # litt rom, så barna i demoen ikke har nådd taket
W = demo_board.told_in(SET["lang"])
if SET["lang"] != "nb":
    demo_board.speak(SET["lang"])


def starters() -> dict:
    out = engine.default_tasks()
    for x in out.values():
        x.update({k: TR(x[k]) for k in ("name", "description", "category")}, **({"kr": 1} if START_AMOUNTS else {}))
    return out


ADULTS = {"eller": f"{W('Mamma')} eller {W('Pappa')}", "og": f"{W('Mamma')} og {W('Pappa')}"}
NAMES = {"switch": "Nintendo Switch", "ps5": "PlayStation 5", "xbox": "Xbox", "appletv": "Apple TV", "pc": "PC"}
AUTO = ("switch", "ps5", "xbox", "appletv")
ADULT: set[str] = set()
DARK = False


def now() -> datetime:
    return NOW + (datetime.now(OSLO) - START)


def build_alex() -> engine.Engine:
    e = engine.Engine(tasks=starters(), tz=ZoneInfo("Europe/Oslo"), settings={"book_bonus_kr": 20, **START_AMOUNTS, "devices": list(NAMES), "free_devices": ["appletv"], "device_names": NAMES})
    monday = NOW.replace(hour=0, minute=0) - timedelta(days=NOW.weekday())
    n = 0

    def task(day: int, hour: float, tid: str, message: str = "", by: str | None = W("Mamma"), photo: bool = False) -> None:
        nonlocal n
        n += 1
        t = monday + timedelta(days=day, hours=hour)
        e.submit_task(t, f"demo{n}", tid, message, photo)
        if by:
            e.approve_task(t + timedelta(minutes=9), f"demo{n}", by)

    def play(day: int, hour: float, device: str, minutes: int) -> None:
        t = monday + timedelta(days=day, hours=hour)
        e.start_session(t, device, minutes)
        e.tick(t + timedelta(minutes=minutes, seconds=5))

    for day, tasks in enumerate((
        ((7.2, "re_seng"), (15, "matboks"), (17.4, "dekke_bord"), (18.2, "tomme_oppvask")),
        ((7.1, "matpakke"), (15.1, "matboks"), (18, "rydde_bord")),
        ((7.2, "re_seng"), (7.4, "matpakke"), (17, "middag_hjelp"), (18.5, "sopla")),
    )):
        for i, (hour, tid) in enumerate(tasks):
            task(day, hour, tid, by=("Mamma", W("Pappa"))[(day + i) % 2])
        play(day, 19, ("switch", "ps5", "switch")[day], 30)
    t = monday + timedelta(days=2, hours=20)
    book = e.submit_book(t, W("Skattejakten på Måkeøya"))
    e.decide_book(t + timedelta(minutes=30), book["bid"], W("Pappa"), True)
    task(3, 7.2, "re_seng")
    task(3, 7.4, "matpakke", by=W("Pappa"))
    task(3, 15.2, "tomme_oppvask", by=W("Mamma"))
    play(3, 15.6, "appletv", 15)
    task(3, 16.1, "matboks", W("Vannflaska også!"), by=None, photo=True)
    e.tasks["matboks"]["photo"] = True
    task(3, 16.2, "sopla", by=None)
    return e


CAT = {"nb": "mate_katten", "da": "fodre_katten"}.get(SET["lang"], "feed_the_cat")


def build_sam() -> engine.Engine:
    """Fem år, uten skjermtid."""
    e = engine.Engine(tasks=starters(), tz=ZoneInfo("Europe/Oslo"), settings={**START_AMOUNTS, "screen_time": False, "devices": [], "device_names": NAMES})
    for tid in ("matpakke", "matboks", "middag_hjelp", "rydde_bord", "tomme_oppvask", "sopla", "handle"):
        del e.tasks[tid]
    e.upsert_task(NOW - timedelta(days=30), {"name": W("Mate katten"), "description": W("En skje i skåla."), "minutes": 0, "kr": 1 if START_AMOUNTS else 2, "category": W("Dyr")}, W("Pappa"))
    for n, (days, tid) in enumerate(((2, "re_seng"), (1, "dekke_bord"), (1, CAT), (0, "re_seng"))):
        t = NOW - timedelta(days=days, hours=2)
        e.submit_task(t, f"sam{n}", tid)
        e.approve_task(t + timedelta(minutes=5), f"sam{n}", W("Mamma"))
    e.submit_task(NOW - timedelta(minutes=4), "sam9", CAT)
    return e


KIDS = {"1": ("Alex", build_alex()), "2": ("Sam", build_sam())}


def owner(part: str, ident: str) -> engine.Engine:
    return next((e for _, e in KIDS.values() if ident in e.replay(now())[part]), KIDS["1"][1])


def snapshot(key: str, parent: bool = False) -> dict:
    t = now()
    name, E = KIDS[key]
    rp = E.replay(t)
    keep = {"task_submitted", "task_approved", "task_rejected", "session_started", "session_ended", "carry_requested", "carry_approved",
            "carry_declined", "book_submitted", "book_approved", "book_declined", "payout_marked", "bonus_granted", "nullstilt"}
    out = {
        **SET, "child": name, "child_id": key, "children": [{"id": k, "name": n} for k, (n, _) in KIDS.items()], "adults": ADULTS, "now": t.isoformat(), "summary": E.summary(t), "tasks": E.task_list(t),
        "submissions": E.submissions(t)[:30], "carries": sorted(rp["carries"].values(), key=lambda c: c["ts"], reverse=True),
        "books": sorted(rp["books"].values(), key=lambda b: b["ts"], reverse=True),
        "device_info": {k: {"name": NAMES[k], "level": "automatisk" if k in AUTO else "aeresord"} for k in E.settings["devices"]},
        "screens": [{"id": k, "name": n, "level": "automatisk" if k in AUTO else "aeresord", "controlled": k in AUTO, "adult": k in ADULT, "failed": False}
                    for k, n in NAMES.items()],
        "settings": E.settings, "history": [x for x in reversed(E.events) if x["type"] in keep][:80]}
    for c in out["children"]:
        p, s = next((p for p in BOARD.people if p.get("kid") == c["id"]), {}), KIDS[c["id"]][1].summary(t)
        c.update(avatar=p.get("avatar"), color=p.get("color"), ready=sum(bool(x["available"]) for x in KIDS[c["id"]][1].task_list(t)), minutes=s["remaining_minutes"] if s["screen_time"] else None, kr=s["kr_week_total"])
    out.update(look=BOARD.look(True, None if parent else key), own_look=BOARD.looks.get(key, ""), dark=DARK)
    if parent:
        out["submissions"] = [{**x, **({"image": proof(x["sid"])} if x.get("photo") else {})} for x in out["submissions"]]
        out["all_tasks"] = list(E.tasks.values())
        out["waiting"] = {k: sum(x["status"] == "venter" for p in ("subs", "carries", "books") for x in e.replay(t)[p].values()) for k, (_, e) in KIDS.items()}
    return out


PROOFS: dict[str, str] = {}


def house_ready() -> None:
    for _, e in KIDS.values():
        e.ready = {r["id"] for r in BOARD.house if r.get("ready") and not r.get("adults")}


def link(rule: dict, name: str, chosen: list) -> None:
    new = {"name": name, "minutes": 10, "kr": 1 if START_AMOUNTS else 5, "max_per_day": 3}
    made = rule.setdefault("made", {})
    for what, key, t in house.plan(rule, name, chosen, {k: e.tasks for k, (_, e) in KIDS.items()}, new):
        e, before = KIDS[key][1], set(KIDS[key][1].tasks)
        e.delete_task(now(), t["id"], W("Mamma")) if what == "delete" else e.upsert_task(now(), t, W("Mamma"))
        made[key] = made.get(key, []) + [x for x in e.tasks if x not in before]


def save_house(b: dict) -> None:
    house.check(BOARD.house, b.get("id"), b["task"], b["kids"], {k: e.tasks for k, (_, e) in KIDS.items()})
    link(house.save(BOARD.house, {**b, "adults": [i for i in adults.grown(BOARD.people) if i in b.get("adults", [])]}), b["task"], b["kids"])
    house_ready()


def drop_house(b: dict) -> None:
    link(next(r for r in BOARD.house if r["id"] == b["id"]), "", [])
    BOARD.house = [r for r in BOARD.house if r["id"] != b["id"]]


def set_house(b: dict, ready: bool) -> None:
    next(r for r in BOARD.house if r["id"] == b["id"]).update(ready=now().isoformat() if ready else None, done=None)
    house_ready()


def house_view() -> dict:
    states = [{"id": i, "name": n, "state": s, "unit": u, "device_class": c} for i, n, s, u, c in demo_board.HOUSE]
    return {"rules": [{**{k: r.get(k) for k in ("id", "kind", "name", "entity", "ready")}, "running": False, "missing": False, "asked": None, "ask": bool(r.get("ask")), "adults": r.get("adults") or [], "task": r.get("task"), "kids": [k for k, (_, e) in KIDS.items() if any(t.get("when") == r["id"] for t in e.tasks.values())]} for r in BOARD.house],
            "kinds": [{"id": k, "name": v["name"], "task": v["task"], "choices": house.suggest(k, states) if k not in house.OWN else []} for k, v in house.KINDS.items()], "bins": True, "post": bool(BOARD.mail["code"] or BOARD.mail["plan"]), "phones": 2}


def submit(e, b) -> None:
    t = e.tasks.get(b["task_id"]) or {}
    if b.get("photo") and t.get("photo"):
        PROOFS[b["sid"]] = b["photo"]
    e.submit_task(now(), b["sid"], b["task_id"], b.get("message", ""), bool(b.get("photo") and t.get("photo")))
    for r in BOARD.house:
        if r["id"] == t.get("when"):
            r["ready"] = None
    house_ready()


def proof(sid: str) -> str:
    return PROOFS.get(sid) or f"/api/familie_oppdrag/bevis/{sid}.jpg"


CHILD_CALLS = {
    "submit": submit,
    "session/start": lambda e, b: e.start_session(now(), b["device"], int(b["minutes"])),
    "session/stop": lambda e, b: e.stop_session(now(), "barn"),
    "carry": lambda e, b: e.request_carryover(now(), int(b["minutes"])),
    "book": lambda e, b: e.submit_book(now(), b["title"]),
}
PARENT_CALLS = {
    "adult": lambda e, b: ADULT.add(b["screen"]) if b["on"] else ADULT.discard(b["screen"]),
    "approve": lambda e, b: owner("subs", b["sid"]).approve_task(now(), b["sid"], W("Mamma")),
    "reject": lambda e, b: owner("subs", b["sid"]).reject_task(now(), b["sid"], W("Mamma"), b.get("reason", "")),
    "carry_decide": lambda e, b: owner("carries", b["rid"]).decide_carryover(now(), b["rid"], W("Mamma"), b["approve"]),
    "book_decide": lambda e, b: owner("books", b["bid"]).decide_book(now(), b["bid"], W("Mamma"), b["approve"], b.get("override", False)),
    "bonus": lambda e, b: e.grant_bonus(now(), b["minutes"], b.get("reason", ""), W("Mamma")),
    "payout": lambda e, b: e.mark_payout(now(), W("Mamma")),
    "reset": lambda e, b: e.reset_all(now(), W("Mamma")),
    "task_save": lambda e, b: e.upsert_task(now(), b["task"], W("Mamma")),
    "task_delete": lambda e, b: e.delete_task(now(), b["id_oppdrag"], W("Mamma")),
}
BOARD = board.Board()
demo_board.fill(BOARD, NOW)
RECIPES = demo_board.RECIPES.get(SET["lang"], demo_board.RECIPES["en"])
SAMPLE = False  # sist hentede lenke ga eksempelet


def recipe(b) -> str:
    """Tekst leses på ordentlig. Demoen er ikke på nettet, så bare lenkene i LINKS gir den riktige oppskriften. Resten gir et eksempel, og siden rundt sier fra."""
    global SAMPLE
    text, n = str(b.get("text") or ""), b.get("n")
    url = recipes.link(text)
    known = next((x for x in demo_board.LINKS if url and x["match"] in url), None)
    if "n" not in b:
        SAMPLE = bool(url and not known)
    if known:
        found = recipes.from_text(known["text"])
        dish = BOARD.add_recipe({**found, "url": url, "site": recipes.site(url), "minutes": known["minutes"]}, b.get("date"), b.get("id"))
        BOARD.recipes[dish["id"]]["photo"] = str(known["plate"])
        return dish["id"]
    found = recipes.from_text(RECIPES[1] if url else text)
    if not found or not found["lines"]:
        raise engine.EngineError("ingen_oppskrift", "Fant ingen ingredienser i teksten. Sett hver ingrediens på sin egen linje.")
    if url:
        shown = recipes.site(url).split(".")[-2:-1] in (["example"], ["eksempel"])  # ellers ville demoen sagt at en ekte side hadde denne oppskriften
        found.update(minutes=25, **({"url": url, "site": recipes.site(url)} if shown else {"name": W("Eksempel") + ": " + found["name"]}))
        n = 1
        if not shown and (same := BOARD._dish(found["name"])):  # samme eksempel én gang, ikke «(2)» og «(3)»
            b = {**b, "id": b.get("id") or same["id"]}
    dish = BOARD.add_recipe({**found, "name": found["name"] or W("Oppskrift")}, b.get("date"), b.get("id"))
    BOARD.recipes[dish["id"]].update(photo=str(n) if n is not None else None, **({"minutes": 60} if n == 0 else {}))
    return dish["id"]


recipe({"text": RECIPES[0], "n": 0, "id": BOARD._dish(W("Fiskegrateng"))["id"]})
for _arg in sys.argv[1:]:
    if _arg.startswith("--folk="):  # flere i familien, for å se hvordan tavla tåler det
        BOARD.people += [dict(p) for p in demo_board.MORE[:max(0, int(_arg[7:]) - 4)]]
groceries = importlib.import_module("fo.groceries")
for _n, _name in enumerate(("2 l melk", "Brød", "Bananer", "Kaffe", "Dopapir", "Norvegia", "4 yoghurt naturell", "Tannkrem", "Kattemat", "500 g kjøttdeig")):
    BOARD.shopping.append({"id": str(_n), "name": W(_name), "done": _name in ("Bananer", "Norvegia")})
BOARD.shop_for[W("kjøttdeig")] = ["Taco"]
BOARD.bought = W({"Melk": 9, "Egg": 8, "Brød": 7, "Ost": 7, "Smør": 5, "Tomater": 5, "Yoghurt": 4, "Pålegg": 4, "Gulrøtter": 3, "Pasta": 3, "Juice": 3, "Vaskemiddel": 2, "Potetgull": 2})


def shop(name: str):
    def run(b):
        now_ = BOARD.shopping
        item = next((x for x in now_ if x["id"] == b.get("id")), None)
        if name in ("add", "dinners"):
            wanted = BOARD.ingredients(b["from"], int(b["days"])) if name == "dinners" else [(x, b.get("for") or "") for x in b.get("items") or [b["name"]]]
            plan = BOARD.shop_plan(now_, wanted, fill=name == "dinners" or bool(b.get("fill")))
            BOARD.shop_apply(plan)
            return sum(p[0] in ("add", "done") for p in plan)
        if name in ("left", "release"):
            day = now().date().isoformat()
            if name == "left":
                return BOARD.shop_left(now_, b.get("dishes"), day)
            plan, gone = BOARD.shop_release(now_, b.get("dishes"), b.get("ids"), day)
            BOARD.shop_apply(plan)
            BOARD.shop_remove(gone)
            return len(plan) + len(gone)
        if name == "clear":
            BOARD.shop_remove([x["id"] for x in now_ if x["done"]])
        elif name == "order":
            BOARD.shop_order(b["sections"])
        elif item is None:
            raise engine.EngineError("ukjent_vare", "Varen er ikke på lista lenger.")
        elif name == "done":
            if item["done"] != b["done"]:
                BOARD.shop_bought(item["name"], back=not b["done"])
            BOARD.shop_done(item["id"], b["done"])
        elif name == "remove":
            BOARD.shop_remove([item["id"]])
        else:
            BOARD.shop_apply([("edit", item["id"], groceries.text(b["name"], b.get("amount") or ""))])
            BOARD.shop_place(b["name"], b.get("section"))
        return None
    return run


def dinner(b) -> None:
    BOARD.set_dinner(b["date"], b["name"], b.get("cook"))
    if b.get("items") is not None and board.clean(b["name"]):
        BOARD.save_dish(b["name"], b["items"])
    if b.get("minutes") is not None and b["date"] in BOARD.dinners:
        BOARD.set_minutes(BOARD.dinners[b["date"]]["dish"], b["minutes"])


MINE: dict[str, dict] = {}  # avtaler lagt inn på tavla
GONE: set[str] = set()


def save_event(b) -> None:
    event = board.read_event(b, [p["id"] for p in BOARD.people], OSLO)
    if b.get("id"):
        GONE.add(b["id"])
        MINE.pop(b["id"], None)
    key = f"ny-{len(MINE) + len(GONE)}"
    MINE[key] = {"id": key, **event}
    if b.get("trip"):
        trips.set_way(BOARD, event, b["trip"].get("walk"), b["trip"].get("mode"), b["trip"].get("before"))


def drop_event(b) -> None:
    GONE.add(str(b["id"]))
    MINE.pop(str(b["id"]), None)


PHOTOS: dict[str, bytes] = {}
PLANS: dict[str, list[str]] = {}


def save_plan(b) -> None:
    for person in b["people"]:
        PLANS[BOARD.save_plan(person, b.get("week"), len(b["pages"]), now().date(), b.get("month"))["id"]] = b["pages"]

GATE = {"token": None, "until": 0.0, "fails": 0}


def people() -> list[dict]:
    return [{**p, "photo": p.get("photo"), "home": p["id"] not in demo_board.AWAY, "where": demo_board.AWAY.get(p["id"]), "away": {**stay.away(p, now().date() - timedelta(days=now().weekday()), 14), **stay.away(p, now().date(), 14)}, "supper": [], "stays": stay.periods(p, now().date()) if p.get("stay") else [], "two_odd": stay.two_odd(p, now().date())} for p in BOARD.people]


def person_phone(b) -> None:
    next(p for p in BOARD.people if p["id"] == b["id"])["phone"] = b.get("phone")


def save_person(b) -> None:
    person = BOARD.save_person(b)
    photo = b.get("photo")
    if photo == "":
        PHOTOS.pop(person["id"], None)
        person.pop("photo", None)
    elif isinstance(photo, str) and photo.startswith("data:image/png;base64,") and len(photo) < 900_000:
        PHOTOS[person["id"]] = base64.b64decode(photo.split(",", 1)[1])
        person["photo"] = secrets.token_hex(4)  # nytt nummer, så nettleseren henter det nye bildet


def fetch_school(b) -> list[dict]:
    name = school.slug(b.get("place") or "")
    if not name:
        raise engine.EngineError("mangler_kommune", "Skriv hvilken kommune dere bor i.")
    try:
        with urllib.request.urlopen(urllib.request.Request((school.SOURCE_COUNTY if b.get("kind") == "fylke" else school.SOURCE).format(name), headers={"User-Agent": "familie-oppdrag"}), timeout=10) as r:
            text = r.read(500_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        raise engine.EngineError("ukjent_kommune", "Fant ingen skolerute for den kommunen. Sjekk skrivemåten, eller legg inn dagene selv.") from err
    except OSError as err:
        raise engine.EngineError("ikke_kontakt", "Får ikke kontakt med skoleruta nå. Prøv igjen senere.") from err
    return school.free_periods(school.parse_ics(text), now().date())


def import_free(b) -> int:
    n = sum(BOARD.add_free(x["name"], x["first"], x["last"], b.get("people"), "skolerute") is not None for x in b["items"][:60])
    BOARD.remember_school(b.get("source"), b.get("people") or [], b.get("all"))
    return n


def waiting() -> list[dict]:
    out = []
    for key, (name, e) in KIDS.items():
        rp = e.replay(now())
        for kind, part, ident, title in (("oppdrag", "subs", "sid", "task_name"), ("sparing", "carries", "rid", None), ("bok", "books", "bid", "title")):
            for x in rp[part].values():
                if x["status"] == "venter":
                    out.append({"kind": kind, "id": x[ident], "kid": key, "name": name, "title": x[title] if title else f"Spare {x['minutes']} min", "ts": x["ts"],
                                "minutes": x.get("minutes") if kind == "oppdrag" and e.settings["screen_time"] else None,
                                "kr": x.get("kr") if kind == "oppdrag" else e.settings["book_bonus_kr"] if kind == "bok" else None, "message": x.get("message", ""), "photo": proof(x[ident]) if x.get("photo") else None})
    return sorted(out, key=lambda x: x["ts"])


def decide(b) -> None:
    e, yes = KIDS[b["kid"]][1], bool(b["yes"])
    if b["kind"] == "oppdrag":
        e.approve_task(now(), b["id"], W("Mamma")) if yes else e.reject_task(now(), b["id"], W("Mamma"), board.clean(b.get("reason")))
    elif b["kind"] == "bok":
        e.decide_book(now(), b["id"], W("Mamma"), yes, True)
    else:
        e.decide_carryover(now(), b["id"], W("Mamma"), yes)


def kids_view(parent: bool = False) -> list[dict]:
    out = []
    for key, (name, e) in KIDS.items():
        s = e.summary(now())
        out.append({"id": key, "name": name, "screen_time": s["screen_time"], "minutes": s["remaining_minutes"], "kr_today": s["kr_today"], "kr_week": s["kr_week_total"],
                    "owed": s["kr_week_total"] - s["kr_paid_out_week"], "session": s["active_session"], "ready": sum(t["available"] for t in e.task_list(now())),
                    "waiting": sum(x["kid"] == key for x in waiting()), **({"tasks": list(e.tasks.values())} if parent else {})})
    return out


ADULT_LOG: list[dict] = []  # hjemme er dette en fil


def log_adult(event: dict) -> None:
    if event["type"] != "adult_done" or BOARD.adult["log"]:
        ADULT_LOG.append(event)


def adult_done(b) -> None:
    if t := adults.tick(BOARD.adult_tasks, b["id"], b["done"], b.get("by"), BOARD.people, now().date()):
        log_adult(adults.event(t["id"], t["text"], t["by"], bool(t["at"]), now()))


def house_done(b) -> None:
    if r := house.tick(BOARD.house, b["id"], b["done"], b.get("by"), adults.cards(BOARD.adult, BOARD.people), now()):
        log_adult(adults.event(r["id"], r["task"], b.get("by"), bool(r.get("done")), now()))


if "--ny" not in sys.argv:
    save_house({"kind": "vask", "entity": "sensor.vaskemaskin_effekt", "name": demo_board.WASHING[0], "task": demo_board.WASHING[1], "text": demo_board.WASHING[2], "kids": ["1"]})
    set_house({"id": BOARD.house[0]["id"]}, True)
    save_house({"kind": "oppvask", "entity": "", "manual": True, "name": W("Oppvaskmaskinen"), "task": KIDS["1"][1].tasks["tomme_oppvask"]["name"], "kids": ["1"]})
    save_house({"kind": "tork", "entity": "sensor.torketrommel_effekt", "name": W("Tørketrommelen"), "task": "", "kids": []})
    BOARD.house[0].update(full=(now() - timedelta(minutes=38)).isoformat())
    BOARD.house[2].update(run=(now() - timedelta(minutes=22)).isoformat(), minutes=48)
    BOARD.adult["on"] = True
    for ago_, hour_, minute_, who_, what_ in demo_board.ADULT_DONE:
        ADULT_LOG.append(adults.event("", W(what_), who_, True, (now() - timedelta(days=ago_)).replace(hour=hour_, minute=minute_)))
    for who_, what_, ahead_, weekly_, done_ in demo_board.ADULT:
        d_ = now().date() + timedelta(days=ahead_)
        t_ = adults.save(BOARD.adult_tasks, {"text": W(what_), "person": who_, "days": [d_.weekday()] if weekly_ else [], "date": d_.isoformat()}, BOARD.people, now().date())
        if done_:
            adult_done({"id": t_["id"], "done": True, "by": who_})


def unlock(b) -> dict:
    if GATE["fails"] >= 5:
        raise engine.EngineError("last", "For mange forsøk. Vent ti minutter og prøv igjen.")
    if b.get("pin") != "2468":
        GATE["fails"] += 1
        raise engine.EngineError("feil_pin", "Feil PIN.")
    GATE.update(token=secrets.token_hex(16), until=time.monotonic() + 300, fails=0)
    return {"token": GATE["token"]}


def pickups(first: date, days: int) -> list[dict]:
    return waste.merge([*BOARD.waste["items"], *waste.expand(BOARD.waste["plans"], first, days)], first, days, BOARD.waste["colors"])


def mail_days(first: date, days: int) -> list[str]:
    return mail.days({"plan": {"weeks": [[1, 3], [0, 2, 4]], "from": "2026-09-14"}} if BOARD.mail["code"] else BOARD.mail, first, days, BOARD.public)


def mail_set(**new) -> None:
    BOARD.mail = {"country": None, "code": None, "days": [], "plan": None, **new}


def mail_view() -> dict:
    d = now().date()
    return {"lookup": mail.SERVICES.get(SET["country"]), "code": BOARD.mail["code"], "from": mail.SERVICES.get(BOARD.mail["country"]), "plan": mail.turned(BOARD.mail["plan"], d) if BOARD.mail["plan"] else None, "next": mail_days(d, 21)[:3]}


def waste_view() -> dict:
    ahead: dict[str, dict] = {}
    for x in pickups(now().date(), 90):
        ahead.setdefault(x["kind"], x)
    return {"address": BOARD.waste["address"], "plans": BOARD.waste["plans"], "next": list(ahead.values()), "calendars": [], "sensors": [], "lookup": True, "remind": {k: BOARD.remind[k] for k in ("on", "time")}, "phones": 1,
            "kinds": [{"id": k, "name": v[0], "color": BOARD.waste["colors"].get(k) or v[1]} for k, v in ((k, waste.KINDS[k]) for k in waste.ORDER)]}


def waste_address(b) -> None:
    BOARD.waste["address"] = {"id": b["id"], "name": b["name"]} if b.get("id") else None
    BOARD.waste["items"] = [{"date": (now().date() + timedelta(days=5)).isoformat(), "name": "Glass- og metallemballasje"}] if b.get("id") else []


PAIRING = tablets.Pairing()
if "--ny" not in sys.argv and "--koble" not in sys.argv:
    BOARD.tablets = [{"id": "demo", "name": W("Kjøkkenet"), "scope": "tavle", "kid": None, "digest": "", "added": "2026-12-28", "seen": now().date().isoformat()}]
AREAS, THINGS = demo_board.house_things()
for _x in (*AREAS, *THINGS):
    _x["name"] = W(_x["name"])
    if "media_title" in _x.get("attributes", {}):
        _x["attributes"]["media_title"] = W(_x["attributes"]["media_title"])
if "--mange" in sys.argv:  # flere rom, og et med mange lys
    AREAS += [{"id": i, "name": W(n), "floor": W(f), "level": lv, "temperature": 20, "humidity": None} for i, n, f, lv in (("kontor", "Kontor", "Andre etasje", 2), ("vask", "Vaskerom", "Første etasje", 1), ("toalett", "Toalett", "Første etasje", 1), ("hoved", "Hovedsoverom", "Andre etasje", 2))]
    THINGS += [{"id": f"light.x{n}", "domain": "light", "area": a, "name": W(t), "state": s, "attributes": {"supported_color_modes": ["brightness"], "brightness": 90 + n * 9}} for n, (a, t, s) in enumerate(
        (("stue", "Juletre", "on"), ("stue", "Leselampe ved vinduet", "on"), ("stue", "Planter", "off"), ("stue", "TV-benk", "on"), ("stue", "Ananas", "unavailable"), ("kontor", "Skrivebord", "on"), ("vask", "Taklys", "off"), ("toalett", "Taklys", "off"), ("hoved", "Taklys", "off")))]
for _x in AREAS:
    _x["floor"] = _x["floor"] and W(_x["floor"])
BOARD.control["on"] = not {"--ny", "--uten-styring"} & set(sys.argv)


def control_view() -> dict:
    return rooms.build(AREAS, THINGS, BOARD.control, machines=[{**house.machine(r, r.get("minutes")), "area": demo_board.STANDS[r["entity"]]} for r in BOARD.house if r["kind"] in house.MACHINES and r["entity"] in demo_board.STANDS])


def control_act(b, adult: bool = False, steps=None) -> dict:
    """Det Home Assistant ellers ville gjort."""
    if b.get("do") == "tomt":
        for r in BOARD.house:
            if r["id"] == b.get("id"):
                house.settle(r)
        house_ready()
        return control_view()
    for domain, service, data, ids in steps or rooms.plan(control_view(), b, adult):
        for x in (x for x in (*THINGS, *MORE) if x["id"] in ids):
            a = x["attributes"]
            if domain in ("light", "switch"):
                x["state"] = "on" if service == "turn_on" else "off"
                if service == "turn_on" and "onoff" not in a.get("supported_color_modes", ["onoff"]):
                    a["brightness"] = round(data["brightness_pct"] * 2.55) if "brightness_pct" in data else a.get("brightness") or 178
                if "color_temp_kelvin" in data:
                    a["color_temp_kelvin"], a["rgb_color"] = data["color_temp_kelvin"], (255, 190, 120)
                if "rgb_color" in data:
                    a["color_temp_kelvin"], a["rgb_color"] = None, data["rgb_color"]
            elif service == "media_pause":
                x["state"] = "paused"
            elif domain == "climate":
                a["temperature"] = data["temperature"]
            elif service == "media_play_pause":
                x["state"] = "paused" if x["state"] == "playing" else "playing"
                a.setdefault("media_title", W("Kveldsmusikk")), a.setdefault("volume_level", .2)
            elif service == "volume_set":
                a["volume_level"] = data["volume_level"]
            elif service in ("lock", "unlock", "open_cover", "close_cover"):
                x["state"] = {"lock": "locked", "unlock": "unlocked", "open_cover": "open", "close_cover": "closed"}[service]
    return control_view()


MORE, LOOSE, TECHNICAL = demo_board.adult_things()
for _x in (*MORE, *LOOSE, *TECHNICAL):
    _x["name"] = W(_x["name"])
STARTED = now() - timedelta(days=3)
if "--sentral" in sys.argv:  # Hjemmesentral er satt opp. Med --begge er Styring på i tillegg
    BOARD.central.update(on=True, mode="auto")
    BOARD.control["on"] = "--begge" in sys.argv
if "--sentral-pin" in sys.argv:
    BOARD.central["pin"] = True
if "--kamera" in sys.argv:
    BOARD.central.update(camera=True, corner="kamera")
if "--delt-av" in sys.argv:
    BOARD.central["chooser"] = "eget"
METERS = {"power": [{"id": "sensor.strom", "name": W("Strømmåler")}], "energy": [{"id": "sensor.kwh", "name": W("Strømmåler energi")}]}


def central_things() -> list[dict]:
    ago = {"lock.gang": 39, "binary_sensor.bod": 14, "lock.stue": 180, "cover.garasje": 420, "binary_sensor.sam": 65}
    return [{"device": None, **x, "changed": now() - timedelta(minutes=ago.get(x["id"], 5000))} for x in (*THINGS, *MORE)]


def central_rooms() -> dict:
    return central.view(AREAS, central_things(), BOARD.central, {**BOARD.control, "on": True})


def central_view() -> dict:
    c, names = BOARD.central, {a["id"]: a["name"] for a in AREAS if a["id"] not in BOARD.central["rooms_off"]}
    want = central.chosen(AREAS, central_things(), c)
    level = [.2, .18, .16, .18, .2, .3, .22, .2, .24, .3, .5, .62, .8, .55, .4, .3, .28, .24, .22, .2, .22, .26, .3, .24, .2, .22, .24, .3, .34, .3, .4, .46, .5, .6, .72, .9, 1, .82, .7, .6, .52, .48, .44, .5, .42, .36, .4, .38]
    cams = [{"id": i, "name": W(n)} for i, n in demo_board.CAMERAS if i not in c["hidden"]] if c["camera"] else []
    known = "--ukjent" not in sys.argv
    return {**central_rooms(), "events": central.events([e for e in central_things() if e["id"] in want and e["area"] in names], names, now(), STARTED), "batteries": central.low_batteries(TECHNICAL),
            "power": None if c["power"] == "" and c["energy"] == "" else {"now": None if c["power"] == "" else 2100 + now().second * 3, "today": None if c["energy"] == "" else 38.4, "bars": [] if c["power"] == "" else [round(x * 5200) for x in level]},
            "cameras": cams if known else [], "camera_login": bool(cams) and not known, "pages_off": c["pages_off"], "corner": c["corner"]}


def central_find() -> dict:
    found = central.judge(AREAS, central_things(), live=False)
    return {"areas": [{"id": a["id"], "name": a["name"], "floor": a["floor"], "things": [x for x in found if x["area"] == a["id"]]} for a in AREAS], "cameras": [{"id": i, "name": W(n)} for i, n in demo_board.CAMERAS],
            "loose": [{"id": x["id"], "name": x["name"], "kind": x["kind"]} for x in central.judge([], LOOSE, live=False)]}


def central_save(b) -> None:
    BOARD.central = central.settings(BOARD.central, b, [a["id"] for a in AREAS], {x["id"] for x in (*THINGS, *MORE)} | {i for i, _ in demo_board.CAMERAS} | {m["id"] for k in METERS.values() for m in k})


def central_gate(handler) -> None:
    if BOARD.central["pin"] and (not GATE["token"] or handler.headers.get("X-Tavle") != GATE["token"] or time.monotonic() > GATE["until"]):
        raise engine.EngineError("sentral_pin", "Tast PIN-koden for å åpne Hjemmesentral.")


DASHBOARDS = [] if "--uten-dashbord" in sys.argv else [{"id": "hjem", "name": "Huset vårt", "admin": False}, {"id": "lovelace", "name": W("Oversikt"), "admin": False}, {"id": "strom", "name": "Strøm", "admin": True}]


def control_settings() -> dict:
    return {**BOARD.control, "dashboards": DASHBOARDS, "ready": True, "fahrenheit": False, "areas": [{"id": a["id"], "name": a["name"], "floor": a["floor"], "all": [{"id": x["id"], "name": x["name"]} for x in THINGS if x["domain"] == "switch" and x["area"] == a["id"]]} for a in AREAS]}


PARENT_BOARD = {
    "styring": lambda b: control_act(b, True) and None,
    "sentral": lambda b: control_act(b, steps=central.plan(central_rooms(), b, True)) and None, "central": central_save, "skjerm/ny": lambda b: PAIRING.approve(BOARD.tablets, b.get("kode"), b.get("navn"), now().date().isoformat()) and None,
    "skjerm/slett": lambda b: setattr(BOARD, "tablets", [t for t in BOARD.tablets if t["id"] != b["id"]]), "adult/settings": lambda b: setattr(BOARD, "adult", adults.settings(BOARD.adult, b, BOARD.people)), "central/find": lambda b: central_find(),
    "control": lambda b: setattr(BOARD, "control", rooms.settings(BOARD.control, b, [a["id"] for a in AREAS], [x["id"] for x in THINGS if x["domain"] == "switch"], DASHBOARDS)),
    "stop/search": lambda b: [{"id": f"demo{n}", "name": f"{b['text'].title()} {x}".strip(), "place": W("Demobyen"), "modes": [m]} for n, (x, m) in enumerate((("", "buss"), (W("skole"), "buss"), (W("stasjon"), "tog")))],
    "stop/routes": lambda b: transport.routes(TRIPS(NOW)), "stop": lambda b: BOARD.save_stop(b, "entur") and None, "stop/delete": lambda b: BOARD.delete_stop(b["id"]),
    "mail/code": lambda b: mail_set(country=SET["country"], code=mail.read_code(SET["country"], b.get("code"))), "mail/plan": lambda b: mail_set(plan=mail.read_plan(b.get("weeks"), now().date())), "mail/off": lambda b: mail_set(),
    "waste/search": lambda b: [{"id": f"demo{n}", "name": f"{b['text'].title()} {n}"} for n in (1, 2, 3)], "waste/address": waste_address, "waste/plan": lambda b: BOARD.save_waste_plan(b),
    "waste/plan/delete": lambda b: BOARD.delete_waste_plan(b["id"]), "waste/color": lambda b: BOARD.waste_color(b["kind"], b["color"]),
    "decide": decide, "bonus": lambda b: KIDS[b["kid"]][1].grant_bonus(now(), int(b["minutes"]), "", W("Mamma")) and None, "payout": lambda b: KIDS[b["kid"]][1].mark_payout(now(), W("Mamma")) and None,
    "task": lambda b: KIDS[b["kid"]][1].upsert_task(now(), b["task"], W("Mamma")) and None, "task/delete": lambda b: KIDS[b["kid"]][1].delete_task(now(), b["id"], W("Mamma")),
    **{n: (lambda b, n=n: BOARD.set_stay(n, b, now().date())) for n in ("stay", "stay/swap", "stay/swap/delete")}, "person": save_person, "person/phone": person_phone, "person/delete": lambda b: BOARD.delete_person(b["id"]), "free": lambda b: BOARD.add_free(b.get("name"), b.get("first"), b.get("last"), b.get("people")) and None,
    "free/delete": lambda b: BOARD.delete_free(b["id"]), "free/fetch": fetch_school, "free/import": import_free, "theme": lambda b: BOARD.set_theme(b["theme"]), "plan": save_plan, "plan/delete": lambda b: BOARD.delete_plan(b["id"]),
    "countdown": lambda b: BOARD.add_countdown(b.get("name"), b.get("date"), now().date()), "countdown/auto": lambda b: BOARD.set_count(b.get("on")), "countdown/delete": lambda b: BOARD.delete_countdown(b["id"]), "message/delete": lambda b: BOARD.remove_message(b["id"]), "state": lambda b: None,
    "house": save_house, "house/delete": drop_house, "house/ready": lambda b: set_house(b, True), "house/try": lambda b: set_house(b, True), "house/skip": lambda b: set_house(b, False),
    "shop/empty": lambda b: BOARD.shop_remove([x["id"] for x in BOARD.shopping]),
    "drive": lambda b: trips.set_settings(BOARD, b), "drive/test": lambda b: None, "drive/locate": lambda b: None, "marks": lambda b: setattr(BOARD, "marks", bool(b["on"])), "cook": lambda b: BOARD.cook.update(on=b["on"], lead=b["lead"]), "cook/try": lambda b: None, "remind": lambda b: BOARD.set_remind(b), "remind/test": lambda b: None, "show": lambda b: BOARD.set_show(b), "picture": lambda b: PICTURES.append(b["data"]), "picture/delete": lambda b: PICTURES.pop(int(b["id"])) and None,
}
PICTURES: list = list(range(5))
CALENDARS = [{"id": "calendar.familien", "name": W("Familien"), "on": True, "private": False, "from": "google", "add": True, "change": True}, {"id": "calendar.jobb", "name": W("Jobb"), "on": True, "private": True, "from": "caldav", "add": True, "change": False},
             {"id": "calendar.fotball", "name": W("Fotball"), "on": False, "private": False, "from": "remote_calendar", "add": False, "change": False}]


def choose(b) -> None:
    for c in CALENDARS:
        c.update(on=c["id"] in b["calendars"], private=c["id"] in b["private"])


def new_calendar(b) -> None:
    CALENDARS.append({"id": f"calendar.ny{len(CALENDARS)}", "name": b["name"], "on": True, "private": False, "from": "local_calendar", "add": True, "change": True})


def feed_view() -> dict:
    f = BOARD.feed
    return {"on": f["on"], "parts": f["parts"], "home": f["on"] and f"http://homeassistant.local:8123/api/familie_oppdrag/kalender/{f['token']}.ics" or None, "away": f["on"] and f"https://demo.example/api/familie_oppdrag/kalender/{f['token']}.ics" or None}


if "--ny" in sys.argv:  # en familie som nettopp har begynt
    BOARD.stops, BOARD.free, BOARD.waste["plans"], BOARD.theme = [], [], [], "linja"
    CALENDARS.clear()
    for _p in BOARD.people:
        _p.pop("school", None)
BOARD.country = SET["country"]
PARENT_BOARD.update({"calendars": choose, "calendar/new": new_calendar, "feed": lambda b: BOARD.set_feed(b), "guide": lambda b: BOARD.set_guide(b), "free/offer": lambda b: BOARD.answer_school(b["id"], b["yes"]), "free/check": lambda b: 0, "free/forget": lambda b: BOARD.forget_school(b["id"])})


def place_search(b) -> list[dict]:
    """Oppdiktede gater, så demoen ikke spør noen på nettet."""
    text = places.turned(b.get("text") or "").casefold()
    street, _, number = text.rpartition(" ") if text[-1:].isdigit() else (text, "", "")
    names = W(["Fjordgata", "Fjellhaugveien", "Fjellveien", "Storgata", "Skolegata", "Nyveien", "Nybakken"]) if SET["country"] == "NO" else ["Storegade", "Skolegade", "Bakkevej", "Stationsvej", "Nygade"] if SET["country"] == "DK" else ["High Street", "Hill Road", "Station Road", "School Lane", "Park Avenue"]
    hits = [n for n in names if street.strip() and any(w.startswith(street.strip()) for w in (n.casefold(), *n.casefold().split(" ")))]
    return [{"text": f"{n} {number}, Fjellhaug" if number else f"{n}, Fjellhaug", "name": f"{n} {number}".strip(), "where": "Fjellhaug", "street": not number} for n in hits][:6]


def place_travel(b) -> dict:
    mode, k = b.get("mode") or BOARD.drive["mode"], places.key(b["place"])
    if mode == "buss":
        at = datetime.fromisoformat(b["start"])
        leave, there = at - timedelta(minutes=32), at - timedelta(minutes=7)
        return {"mode": mode, "name": b["place"], "leave": leave.isoformat(), "arrive": there.isoformat(), "min": 25, "legs": [{"mode": "buss", "line": "4", "from": "Fjellhaug", "at": (leave + timedelta(minutes=5)).isoformat()}], "walk": places.before_start(leave.isoformat(), at)}
    km = 2 + sum(map(ord, k)) % 70 / 10
    known = BOARD.places.setdefault(k, {"name": b["place"]})
    known[mode] = {"min": round(km * {"bil": 1.7, "sykkel": 4, "gange": 12}[mode]) + 1, "km": round(km, 1)}
    return {"mode": mode, "name": known["name"], **known[mode], "walk": places.leave_before(known[mode]["min"])}


BOARD_CALLS = {
    "place/search": place_search, "place/travel": place_travel,
    "adult": lambda b: adults.save(BOARD.adult_tasks, b, BOARD.people, now().date()) and None, "adult/delete": lambda b: setattr(BOARD, "adult_tasks", [t for t in BOARD.adult_tasks if t["id"] != b["id"]]),
    "adult/done": adult_done,
    "house/done": house_done,
    "remember": lambda b: BOARD.save_remember(b), "remember/delete": lambda b: BOARD.delete_remember(b["id"]), "remember/done": lambda b: BOARD.tick(b["date"], b["id"], b["done"]),
    "trip": lambda b: trips.save(BOARD, b), "trip/driver": lambda b: trips.set_driver(BOARD, b), "trip/gone": lambda b: BOARD.tick(b["start"][:10], trips.token(trips.occasion(b)), True),
    "message": lambda b: BOARD.add_message(now(), b.get("text"), b.get("who"), int(b.get("days") or 1)) and None, "message/delete": lambda b: BOARD.remove_message(b["id"]), "event": save_event, "event/delete": drop_event,
    "dish": lambda b: BOARD.save_dish(b["name"], b["items"], b.get("id")) and None, "dish/delete": lambda b: BOARD.delete_dish(b["id"]),
    "house/ready": lambda b: set_house(b, True), "house/try": lambda b: set_house(b, True), "house/skip": lambda b: set_house(b, False),
    "dinner": dinner, "dish/minutes": lambda b: BOARD.set_minutes(b["id"], b.get("minutes")), "dinner/time": lambda b: BOARD.set_dinner_time(b["date"], b.get("at"), bool(b.get("weekly")), "17:00"), "recipe/fetch": recipe, "recipe/portions": lambda b: BOARD.set_portions(b["id"], b["want"]),
    **{f"shop/{n}": shop(n) for n in ("add", "done", "clear", "dinners", "remove", "edit", "order", "left", "release")},
}


def board_month(first: str) -> dict:
    t, day = now(), date.fromisoformat(first)
    own = [{**e, "editable": True} for e in (*(e for n in range(6) for e in demo_board.events(t, day + timedelta(days=7 * n))), *MINE.values()) if e["id"] not in GONE]
    shown = doubles.merge(own, [{**e, "editable": False} for e in BOARD.school_events(day, 42, OSLO)], BOARD.people)[0]
    return {"first": first, "events": trips.add(BOARD, shown, demo_board.weather(t)["hours"]), "waste": pickups(day, 42), "mail": mail_days(day, 42)}


def board_state(week: str | None = None, **extra) -> dict:
    t = now()
    monday = date.fromisoformat(week) if week else t.date() - timedelta(days=t.weekday())
    return {**SET, "now": t.isoformat(), "dark": DARK, "people": people(), "kids": kids_view(), "events": trips.add(BOARD, doubles.merge([{**e, "editable": True} for e in (*demo_board.events(t, monday), *demo_board.events(t, monday + timedelta(days=7)), *MINE.values()) if e["id"] not in GONE], [{**e, "editable": False} for e in BOARD.school_events(monday, 14, OSLO)], BOARD.people)[0], demo_board.weather(t)["hours"]), "weather": demo_board.weather(t), "dinner_time": "17:00", "cook_on": BOARD.cook["on"], "cook_lead": BOARD.cook["lead"],
            "mail": {"days": mail_days(monday, 14), "today": t.hour < mail.UNTIL and t.date().isoformat() in mail_days(t.date(), 1) and "post" not in BOARD.done.get(t.date().isoformat(), [])}, "travel": {k: {"name": x["name"], **{m: x[m] for m in places.MODES if m in x}} for k, x in BOARD.places.items()}, "places_on": BOARD.drive["places"], "travel_mode": BOARD.drive["mode"], "waste": pickups(monday, 14), "pickup": pickups(t.date(), 2), "bins_out": "dunker" in BOARD.done.get((t.date() + timedelta(days=1)).isoformat(), []), "stops": [{**{k: s[k] for k in ("id", "name", "walk")}, "credit": transport.CREDIT["entur"], "ready": True, "departures": transport.upcoming(s, TRIPS(NOW), t)} for s in BOARD.stops],
            "house_all": [{**{k: r[k] for k in ("id", "name", "kind")}, "ready": r.get("ready")} for r in BOARD.house if r["kind"] not in house.OWN],
            "house": [{"id": r["id"], "name": r["name"], "kind": r["kind"]} for r in BOARD.house if r.get("ready") and not r.get("adults") and r["kind"] not in house.OWN],
            "waiting": len(waiting()), **BOARD.view(t), "control": {**BOARD.view(t)["control"], "dashboard": rooms.dashboard(BOARD.control, DASHBOARDS, True)}, **BOARD.shop_view(BOARD.shopping), **extra}


INDEX = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Familie-oppdrag</title>
<body style="font:20px system-ui;padding:40px"><h1>Familie-oppdrag, demo</h1><h2>Familietavla</h2><p style="line-height:2.4"><a href="/tavle/?drakt=huset">Huset</a><br><a href="/tavle/?drakt=fargene">Fargene</a><br>
<a href="/tavle/?drakt=dognet">Døgnet</a><br><a href="/tavle/">Tidslinja</a></p><h2>Oppdrag</h2><p><a href="/barn/">Barnesiden</a></p>
<p><a href="/voksen/">Foreldresiden</a> (PIN 2468)</p><p>Alt er oppdiktet, og ingenting lagres.</p>"""
PARENT = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Foreldre</title>
<style>:root{--primary-color:#1f6f5c;--primary-background-color:#f6f3ec;--card-background-color:#fff;--primary-text-color:#1f2a37;
--secondary-text-color:#5b6472;--divider-color:#e5dfd0;--error-color:#b4402e;--paper-font-body1_-_font-family:system-ui,sans-serif}
@media(prefers-color-scheme:dark){:root{--primary-color:#4fb59b;--primary-background-color:#12181b;--card-background-color:#1c2529;
--primary-text-color:#eef2f1;--secondary-text-color:#a3b0b2;--divider-color:#2d383c}}
html,body{margin:0;height:100%;background:var(--primary-background-color)}</style><script>window.FO_MAPPE="/tavle/";window.SET=SETT;</script><script src="/panel.js"></script><script>
var open=location.hash==="#apen",p=document.createElement("familie-oppdrag-panel");
p.hass={callWS:function(m){var t=m.type.split("/")[1];
if(t==="pin_status")return Promise.resolve(Object.assign({has_pin:true,unlocked:open},window.SET));
if(t==="pin_lock"){open=false;return Promise.resolve({})}
if(t==="pin_unlock")return m.pin==="2468"?Promise.resolve({}):Promise.reject({message:"Feil PIN."});
return fetch("/ws/"+t,{method:"POST",body:JSON.stringify(m)}).then(function(r){return r.json().then(function(j){if(!r.ok)throw j;return j})})}};
document.addEventListener("DOMContentLoaded",function(){document.body.appendChild(p)})</script><body>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, code=200, kind="application/json"):
        data = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if getattr(self, "cookie", None):
            self.send_header("Set-Cookie", self.cookie)
            self.cookie = None
        self.end_headers()
        self.wfile.write(data)

    def kid(self, body=None):
        key = (parse_qs(urlsplit(self.path).query).get("barn") or [(body or {}).get("barn")])[0]
        return key if key in KIDS else "1"

    def unpaired(self) -> bool:
        """Med --koble må skjermen kobles til først, slik det er hjemme. Ellers slipper alle inn i demoen."""
        inside = "/api/familie_oppdrag/skjerm/" in self.path
        self.path = self.path.replace("/api/familie_oppdrag/skjerm/", "/api/familie_oppdrag/", 1)
        if not inside or "--koble" not in sys.argv or self.path.endswith("/par"):
            return False
        jar = dict(x.strip().split("=", 1) for x in (self.headers.get("Cookie") or "").split(";") if "=" in x)
        if tablets.find(BOARD.tablets, jar.get(tablets.COOKIE)):
            return False
        self.reply({**SET, "code": "koble_til", "message": "Skjermen må kobles til på nytt."}, 401)
        return True

    def do_GET(self):
        if self.unpaired():
            return
        path = self.path.split("?")[0]
        pages = {"/": lambda: INDEX, "/voksen/": lambda: PARENT, "/barn/": lambda: (ROOT / "frontend/barn.html").read_bytes(),
                 "/tavle/": lambda: (ROOT / "frontend/tavle.html").read_bytes(), "/tavle/barn.html": lambda: (ROOT / "frontend/barn.html").read_bytes()}
        if path in pages:
            page = pages[path]()
            self.reply(page.replace("SETT", json.dumps({**SET, "look": BOARD.look(True), "dark": DARK})) if isinstance(page, str) else page, kind="text/html")
        elif path in {f"/{x['id']}" for x in DASHBOARDS}:
            self.reply(demo_board.dashboard(next(x["name"] for x in DASHBOARDS if path == f"/{x['id']}")), kind="text/html")
        elif path == "/panel.js":
            self.reply((ROOT / "frontend/panel.js").read_bytes(), kind="text/javascript")
        elif path.endswith("/skjerm.js"):
            self.reply((ROOT / "frontend/skjerm.js").read_bytes(), kind="text/javascript")
        elif path.endswith("/sprak.js"):
            self.reply((ROOT / "frontend/sprak.js").read_bytes(), kind="text/javascript")
        elif "/sprak/" in path and (ROOT / "frontend/sprak" / Path(path).name).is_file():
            self.reply((ROOT / "frontend/sprak" / Path(path).name).read_bytes())
        elif path == "/api/familie_oppdrag/barn/state":
            self.reply(snapshot(self.kid()))
        elif path.endswith(("/tavle/pdf/pdf.js", "/tavle/pdf/worker.js")):
            self.reply((ROOT / "frontend/tavle/pdf" / Path(path).name).read_bytes(), kind="text/javascript")
        elif "/tavle/" in path and not path.startswith("/api/") and (ROOT / "frontend/tavle" / Path(path).name).is_file():
            kind = {".css": "text/css", ".js": "text/javascript", ".woff2": "font/woff2", ".jpg": "image/jpeg"}.get(Path(path).suffix, "text/plain")
            self.reply((ROOT / "frontend/tavle" / Path(path).name).read_bytes(), kind=kind)
        elif path.startswith("/api/familie_oppdrag/tavle/bilde/") and Path(path).name in PHOTOS:
            self.reply(PHOTOS[Path(path).name], kind="image/png")
        elif path == "/api/familie_oppdrag/tavle/vis":
            self.reply([str(n) for n in range(len(PICTURES))])
        elif path.startswith(("/api/familie_oppdrag/tavle/vis/", "/api/familie_oppdrag/tavle/liten/")):
            x = PICTURES[int(Path(path).name)]
            self.reply(demo_board.picture(x), kind="image/svg+xml") if isinstance(x, int) else self.reply(base64.b64decode(x.split(",", 1)[1]), kind="image/jpeg")
        elif path.startswith("/api/familie_oppdrag/tavle/rettbilde/") and Path(path).name in BOARD.recipes:
            self.reply(demo_board.plate(int(BOARD.recipes[Path(path).name]["photo"] or 0)), kind="image/svg+xml")
        elif path.startswith("/api/familie_oppdrag/tavle/plan/"):
            ident, _, page = path.split("/tavle/plan/")[1].partition("/")
            x = PLANS[ident][int(page)] if ident in PLANS else next(p["person"] for p in BOARD.plans if p["id"] == ident)
            self.reply(base64.b64decode(x.split(",", 1)[1]), kind="image/jpeg") if ident in PLANS else self.reply(demo_board.week_plan(x, SET["lang"]), kind="image/svg+xml")
        elif path.startswith("/api/familie_oppdrag/tavle/oppskrift/") and (r := BOARD.recipe_view(Path(path).name)):
            self.reply(r)
        elif path.startswith("/api/familie_oppdrag/bevis/"):
            self.reply(demo_board.LUNCHBOX, kind="image/svg+xml")
        elif path == "/api/familie_oppdrag/tavle/varer":
            self.reply([{"name": n[:1].upper() + n[1:], "icon": i, "section": s} for n, (s, i) in groceries.LISTS.get(SET["lang"], groceries.ENGLISH).items()])
        elif path == "/api/familie_oppdrag/tavle/state":
            self.reply(board_state(self.week()))
        elif path == "/api/familie_oppdrag/tavle/styring":
            self.reply(control_view())
        elif path == "/api/familie_oppdrag/tavle/historikk":
            self.reply(adults.history(ADULT_LOG, BOARD.people, int(parse_qs(urlsplit(self.path).query)["antall"][0])))
        elif path == "/api/familie_oppdrag/tavle/sentral" or path.startswith("/api/familie_oppdrag/tavle/kamera/"):
            try:
                central_gate(self)
            except engine.EngineError as err:
                return self.reply({"code": err.code, "message": err.message}, 400)
            self.reply(central_view()) if path.endswith("/sentral") else self.reply(demo_board.camera_picture([i for i, _ in demo_board.CAMERAS].index(path.split("/kamera/")[1])), kind="image/svg+xml")
        elif path == "/api/familie_oppdrag/tavle/maaned":
            self.reply(board_month(parse_qs(urlsplit(self.path).query)["fra"][0]))
        else:
            self.reply({}, 404)

    def week(self):
        return (parse_qs(urlsplit(self.path).query).get("uke") or [None])[0]

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.unpaired():
            return
        if self.path == "/api/familie_oppdrag/par":
            try:
                if not body.get("hemmelig"):
                    return self.reply({**SET, **PAIRING.begin(body.get("hva"), None, "demo")})
                key = PAIRING.collect(BOARD.tablets, body["hemmelig"])
                self.cookie = key and f"{tablets.COOKIE}={key}; Path=/api/familie_oppdrag/skjerm; HttpOnly; SameSite=Strict"
                return self.reply({**SET, "klar": bool(key)})
            except engine.EngineError as err:
                return self.reply({**SET, "code": err.code, "message": err.message}, 400)
        if self.path.startswith("/api/familie_oppdrag/tavle/"):
            name = urlsplit(self.path).path.split("/tavle/")[1]
            try:
                if name == "pin":
                    return self.reply(unlock(body))
                if name == "styring":
                    return self.reply(control_act(body))
                if name == "sentral":
                    central_gate(self)
                    control_act(body, steps=central.plan(central_rooms(), body) or [("ingen", "", {}, [])])
                    return self.reply(central_view())
                if name.startswith("voksen/"):
                    if not GATE["token"] or self.headers.get("X-Tavle") != GATE["token"] or time.monotonic() > GATE["until"]:
                        return self.reply({"code": "pin_kreves", "message": "Tast PIN-koden på nytt."}, 401)
                    GATE["until"] = time.monotonic() + 300
                    res = PARENT_BOARD[name[7:]](body)
                    return self.reply(board_state(self.week(), voksen={"tablets": tablets.view(BOARD.tablets), "adult": {**BOARD.adult, "people": adults.grown(BOARD.people)}, "control": control_settings(), "central": {**BOARD.central, "meters": METERS}, "waiting": waiting(), "kids": kids_view(True), "stops": BOARD.stops, "house": house_view(), "all_calendars": CALENDARS, "calendars": [c for c in CALENDARS if c["on"]], "hidden": [], "guide": BOARD.guide, "feed": feed_view(), "mail": mail_view(), "marks": BOARD.marks, "count": BOARD.count_view(now().date()), "phone_list": [{"id": "mobile_app_mamma", "name": W("Mamma") + " iPhone"}, {"id": "mobile_app_pappa", "name": W("Pappa") + " Pixel"}], "cook": {**{k: BOARD.cook[k] for k in ("on", "lead")}, "phones": 2, "missing": []}, "schools": BOARD.schools, "drive": {**BOARD.drive, "phones": 1, "voice": True, "can_locate": [p["id"] for p in BOARD.people if not p.get("kid")], "lights": [{"id": "light.gang", "name": W("Lys i gangen")}], "speakers": [{"id": "media_player.kjokken", "name": W("Kjøkkenet")}]}, "address": "http://homeassistant.local:8123/tavla", "waste": waste_view(), "school": "skoleruta" if SET["country"] == "NO" else "openholidays" if SET["country"] in school.OPEN else None, "pictures": [{"id": str(n), "own": True} for n in range(len(PICTURES))]}, result=res))
                added = BOARD_CALLS[urlsplit(self.path).path.split("/tavle/")[1]](body)
                return self.reply(board_state(self.week(), added=added if isinstance(added, (int, str, list, dict)) else 0))
            except engine.EngineError as err:
                return self.reply({"code": err.code, "message": err.message}, 400)
        child = self.path.startswith("/api/familie_oppdrag/barn/")
        path = urlsplit(self.path).path
        name = path.split("/barn/")[1] if child else path[4:]
        key = self.kid(body)
        try:
            if child:
                BOARD.set_kid_look(key, body.get("look")) if name == "look" else CHILD_CALLS[name](KIDS[key][1], body)
            elif name == "look":
                BOARD.set_look(body["look"])
            elif name != "state":
                PARENT_CALLS[name](KIDS[key][1], body)
            self.reply(snapshot(key, parent=not child))
        except engine.EngineError as err:
            self.reply({"code": err.code, "message": err.message}, 400)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    port = int(args[0]) if args else 8099
    DARK = "--mork" in sys.argv
    host = "0.0.0.0" if "--nett" in sys.argv else "127.0.0.1"
    print(f"Åpne http://127.0.0.1:{port}/  (Ctrl+C stopper)")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
