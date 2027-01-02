"""Prøver det familien legger inn på tavla."""
import importlib.util
import sys
import types
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
pkg = types.ModuleType("fo_board")
pkg.__path__ = [str(ROOT)]
sys.modules["fo_board"] = pkg
board = importlib.import_module("fo_board.board")
EngineError = importlib.import_module("fo_board.engine").EngineError
OSLO = ZoneInfo("Europe/Oslo")


def plan(b, have, wanted, fill=False):
    return b.shop_plan([{"id": n, "name": x, "done": False} for n, x in enumerate(have)], wanted, fill)


def test_new_dish_is_remembered_with_its_own_items():
    b = board.Board()
    b.save_dish("Pannekaker", ["Egg", "Melk"])
    b.set_dinner("2026-09-18", " Fiskeboller ", "Pappa")
    b.save_dish("fiskeboller", ["Fiskeboller", " Karri ", ""])
    assert [d["name"] for d in b.dishes.values()] == ["Pannekaker", "fiskeboller"]
    assert plan(b, ["Karri"], b.ingredients("2026-09-18", 1), True) == [("add", None, "Fiskeboller")]


def test_rename_follows_the_menu_and_refuses_duplicates():
    b = board.Board()
    b.set_dinner("2026-09-18", "Suppe")
    b.save_dish("Taco", [])
    ident = b.dinners["2026-09-18"]["dish"]
    b.save_dish("Tomatsuppe", [], ident)
    assert b.dinners["2026-09-18"]["name"] == "Tomatsuppe"
    with pytest.raises(EngineError):
        b.save_dish("taco", [], ident)


def test_same_item_only_once_and_empty_name_clears_the_day():
    b = board.Board()
    for day, name in (("2026-09-18", "A"), ("2026-09-19", "B")):
        b.set_dinner(day, name)
        b.save_dish(name, ["Melk", name])
    assert [p[2] for p in plan(b, [], b.ingredients("2026-09-18", 7), True)] == ["Melk", "A", "B"]
    b.set_dinner("2026-09-18", "")
    assert "2026-09-18" not in b.dinners


def test_event():
    e = board.read_event({"title": "Tannlege", "date": "2026-09-18", "start": "14:30", "end": "15:30", "people": ["alex", "ukjent"]}, ["alex"], OSLO)
    assert e["people"] == ["alex"] and e["start"] == "2026-09-18T14:30:00+02:00"
    assert board.read_event({"title": "Ferie", "date": "2026-12-31", "all_day": True}, [], OSLO)["end"] == "2027-01-01"
    for bad in ({"title": ""}, {"date": "tull"}, {"end": "14:00"}, {"start": "25:00"}, {"start": None}):
        with pytest.raises(EngineError):
            board.read_event({"title": "x", "date": "2026-09-18", "start": "14:30", "end": "15:30", **bad}, [], OSLO)


def family():
    b = board.Board()
    ids = [b.save_person({"name": n, "school": s})["id"] for n, s in (("Alex", {"3": ["08:30", "14:00"], "4": ["08:30", "13:00"]}), ("Sam", None))]
    return b, *ids


def test_view_hides_old_messages_and_counts_down():
    b = board.Board({"countdowns": [{"id": "1", "name": "Før", "date": "2026-01-01"}, {"id": "2", "name": "Jul", "date": "2026-12-24"}]})
    b.add_message(datetime(2026, 9, 10, tzinfo=OSLO), "Gammel", None)
    b.add_free("Høstferie", "2026-10-05", "2026-10-09")
    b.add_free("Planleggingsdag", "2026-09-21", None)
    v = b.view(datetime(2026, 9, 17, 12, tzinfo=OSLO))
    assert v["messages"] == [] and [(c["name"], c["days"]) for c in v["countdowns"]] == [("Høstferie", 18), ("Jul", 98)]


def test_people_get_their_own_animal_and_color():
    b, *_ = family()
    assert len({p["avatar"] for p in b.people}) == len({p["color"] for p in b.people}) == 2
    with pytest.raises(EngineError):
        b.save_person({"name": "alex"})
    with pytest.raises(EngineError):
        b.save_person({"name": "Ny", "school": {"0": ["14:00", "08:00"]}})


def test_free_day_takes_away_school_and_weekly_reminders():
    b, alex, sam = family()
    b.save_remember({"text": "Gymtøy", "person": alex, "days": [4]})
    b.save_remember({"text": "Farmor kommer", "date": "2026-09-18"})
    friday = date(2026, 9, 18)
    assert [r["text"] for r in b.pack(friday)] == ["Gymtøy", "Farmor kommer"]
    assert [e["title"] for e in b.school_events(date(2026, 9, 17), 2, OSLO)] == ["Skole", "Skole"]
    b.add_free("Planleggingsdag", "2026-09-18", None)
    assert [r["text"] for r in b.pack(friday)] == ["Farmor kommer"]
    assert [(e["title"], e["people"]) for e in b.school_events(date(2026, 9, 17), 2, OSLO)] == [("Skole", [alex]), ("Planleggingsdag", [alex])]
    assert b.add_free("Igjen", "2026-09-18", "2026-09-18") is None


def test_tick_and_delete_person():
    b, alex, _ = family()
    b.save_remember({"text": "Nøkkel", "person": alex, "days": [0, 1, 2, 3, 4]})
    ident = b.remember[0]["id"]
    b.tick("2026-09-17", ident, True)
    assert b.pack(date(2026, 9, 17))[0]["done"] and not b.pack(date(2026, 9, 18))[0]["done"]
    b.delete_person(alex)
    assert b.remember == [] and len(b.people) == 1


ICS = """BEGIN:VCALENDAR
BEGIN:VEVENT
DTSTART;VALUE=DATE:20261005
DTEND;VALUE=DATE:20261010
SUMMARY:Høst
 ferie
END:VEVENT
BEGIN:VEVENT
DTSTART;VALUE=DATE:20270618
DTEND;VALUE=DATE:20270619
SUMMARY:Siste skoledag
END:VEVENT
BEGIN:VEVENT
DTSTART;VALUE=DATE:20270823
DTEND;VALUE=DATE:20270824
SUMMARY:Første skoledag
END:VEVENT
BEGIN:VEVENT
DTSTART:20270101T100000Z
SUMMARY:Ikke hele dagen
END:VEVENT
END:VCALENDAR
"""


def test_school_calendar():
    school = importlib.import_module("fo_board.school")
    events = school.parse_ics(ICS.replace("\n", "\r\n"))
    assert school.free_periods(events, date(2026, 9, 17)) == [
        {"name": "Høstferie", "first": "2026-10-05", "last": "2026-10-09"}, {"name": "Sommerferie", "first": "2027-06-19", "last": "2027-08-22"}]
    assert school.free_periods(events, date(2026, 11, 1))[0]["name"] == "Sommerferie"
    assert [school.slug(x) for x in ("Tromsø", "Bærum kommune", "Østre Toten", "../x")] == ["tromso", "baerum", "ostre-toten", "x"]


def test_shopping_adds_up_amounts():
    b = board.Board()
    assert plan(b, ["2 l melk"], [("1 l melk, brød og 6 egg", "")]) == [("edit", 0, "3 l melk"), ("add", None, "Brød"), ("add", None, "6 egg")]
    assert plan(b, ["Melk"], [("melk", "Grøt")]) == [] and b.shop_for["melk"] == ["Grøt"]
    assert plan(b, ["400 g kjøttdeig"], [("500 g kjøttdeig", "Taco")], True) == []
    done = [{"id": 5, "name": "2 brød", "done": True}]
    assert b.shop_plan(done, [("brød", "")]) == [("edit", 5, "Brød"), ("done", 5, "")]


def test_shopping_view_learns():
    b = board.Board()
    b.shop_apply(plan(b, [], [("2 l lettmelk, skruer, melkesjokolade", "")]))
    v = {x["name"]: x for x in b.shop_view(b.shopping)["shopping"]}
    assert (v["Lettmelk"]["amount"], v["Lettmelk"]["section"], v["Skruer"]["section"], v["Melkesjokolade"]["section"]) == ("2 l", "kjol", "annet", "snacks")
    b.shop_place("Skruer", "hus")
    b.shop_order(["hus", "tull"])
    b.shop_bought("2 l lettmelk")
    b.shop_bought("Egg")
    v = b.shop_view(b.shopping)
    assert next(x for x in v["shopping"] if x["name"] == "Skruer")["section"] == "hus" and v["aisles"][0]["id"] == "hus" and len(v["aisles"]) == 12
    assert [x["name"] for x in v["often"]] == ["Egg"]


transport = importlib.import_module("fo_board.transport")
waste = importlib.import_module("fo_board.waste")


def test_departures_from_entur():
    def call(line, way, to, at, **more):
        return {"realtime": True, "cancellation": False, "aimedDepartureTime": at, "expectedDepartureTime": at, "quay": {"publicCode": "10"}, "destinationDisplay": {"frontText": to},
                "serviceJourney": {"journeyPattern": {"directionType": way}, "line": {"id": f"X:{line}", "publicCode": line, "transportMode": "bus"}}, **more}
    raw = {"data": {"stopPlace": {"estimatedCalls": [
        call("2", "outbound", "Lund via Kolstad", "2026-12-27T14:46:00+01:00"), call("2", "inbound", "Strindheim", "2026-12-27T14:38:00+01:00"),
        call("R70", "unknown", "Ler", "2026-12-27T14:44:00+01:00"), call("2", "outbound", "Lund", "2026-12-27T15:06:00+01:00", cancellation=True)]}}}
    items = transport.read_departures("entur", raw)
    assert [(d["line"], d["route"]) for d in items] == [("2", "X:2|inbound"), ("R70", "X:R70|Ler"), ("2", "X:2|outbound"), ("2", "X:2|outbound")]
    assert [(r["line"], r["to"]) for r in transport.routes(items)] == [("2", ["Lund via Kolstad", "Lund"]), ("2", ["Strindheim"]), ("R70", ["Ler"])]
    now = datetime(2026, 12, 27, 14, 40, tzinfo=OSLO)
    assert [d["to"] for d in transport.upcoming({"routes": [], "walk": 5}, items, now)] == ["Lund via Kolstad", "Lund"]
    assert [d["off"] for d in transport.upcoming({"routes": ["X:2|outbound"], "walk": 0}, items, now)] == [False, True]
    with pytest.raises(EngineError):
        transport.read_departures("entur", {"data": {"stopPlace": None}})


def test_departures_from_transitous():
    raw = {"stopTimes": [{"place": {"departure": "2026-12-27T13:25:00Z", "scheduledDeparture": "2026-12-27T13:24:00Z", "track": "3"}, "mode": "SUBURBAN", "realTime": True, "headsign": "Ahrensfelde", "routeId": "r1", "directionId": "1", "displayName": "S7"},
                         {"place": {"arrival": "2026-12-27T13:26:00Z"}, "mode": "BUS", "headsign": "Slutt"}]}
    items = transport.read_departures("transitous", raw)
    assert [(d["line"], d["mode"], d["route"], d["track"]) for d in items] == [("S7", "tog", "r1|1", "3")]
    assert transport.source_for("NO") == "entur" and transport.source_for("DE") == "transitous" and transport.source_for(None) == "entur"
    assert transport.search("entur", "Torget", 63.43051, 10.39506)[2]["params"]["lat"] == "63.4"  # aldri den nøyaktige adressen


def test_waste_names_and_plans():
    names = {"Matavfall- OBS! NY APP, se trv.no": ("Matavfall", "mat"), "Papp og papir": ("Papp og papir", "papir"), "Glass- og metallemballasje": ("Glass- og metallemballasje", "glass"), "Restavfall": ("Restavfall", "rest"),
             "Plastemballasje": ("Plastemballasje", "plast"), "Biotonne": ("Biotonne", "mat"), "Restmüll": ("Restmüll", "rest"), "Garden waste": ("Garden waste", "hage"), "Juletre": ("Juletre", "tre"), "Ukjent ting": ("Ukjent ting", "annet")}
    for raw, wanted in names.items():
        x = waste.item("2026-12-28", raw, {})
        assert (x["name"], x["kind"]) == wanted
    b = board.Board()
    b.save_waste_plan({"kind": "rest", "first": "2026-12-01", "weeks": 2})
    first = date(2026, 12, 27)
    assert [x["date"] for x in waste.expand(b.waste["plans"], first, 30)] == ["2026-12-29", "2027-01-12"]
    assert waste.expand(b.waste["plans"], date(2026, 11, 1), 32)[0]["date"] == "2026-12-01"
    both = waste.merge([{"date": "2026-12-29", "name": "Restavfall"}, *waste.expand(b.waste["plans"], first, 14)], first, 14, {"rest": "#123456"})
    assert [(x["date"], x["color"]) for x in both] == [("2026-12-29", "#123456")]
    for bad in ({"kind": "x", "first": "2026-12-01"}, {"kind": "rest", "first": "i går"}, {"kind": "rest", "first": "2026-12-01", "weeks": 99}):
        with pytest.raises(EngineError):
            b.save_waste_plan(bad)
    assert waste.read_trv_plan({"calendar": [{"dato": "2027-01-04T00:00:00", "fraksjon": "Plastemballasje"}]}) == [{"date": "2027-01-04", "name": "Plastemballasje"}]


def test_stops_survive_saving():
    b = board.Board()
    s = b.save_stop({"stop": "NSR:StopPlace:1", "name": "Torget", "walk": "7", "routes": ["a|1"]}, "entur")
    b.save_stop({**s, "walk": 3}, "transitous")
    again = board.Board(b.dump())
    assert again.stops == [{**s, "walk": 3}] and again.waste["plans"] == []
    for n in range(3):
        b.save_stop({"stop": str(n), "name": "x"}, "entur")
    with pytest.raises(EngineError):
        b.save_stop({"stop": "9", "name": "x"}, "entur")


def test_after_school_only_on_some_days():
    b = board.Board()
    week = {str(d): ["08:30", "14:00"] + ([] if d == 2 else ["16:30"]) for d in range(5)}
    b.save_person({"name": "Liv", "school": week, "place": {"kind": "barneskole"}})
    again = board.Board(b.dump())
    assert again.people[0]["school"] == week
    events = again.school_events(date(2026, 9, 14), 7, OSLO)
    assert [date.fromisoformat(e["start"][:10]).weekday() for e in events if e["title"] == "Skole"] == [0, 1, 2, 3, 4]
    assert [date.fromisoformat(e["start"][:10]).weekday() for e in events if e["title"] == "SFO"] == [0, 1, 3, 4]


def test_each_child_has_its_own_place_and_hours():
    b = board.Board()
    week = {str(d): ["08:30", "14:00", "16:30"] for d in range(5)}
    lower = b.save_person({"name": "Liv", "school": week, "place": {"kind": "barneskole", "name": "Fjellhaug"}})["id"]
    upper = b.save_person({"name": "Ola", "school": {"4": ["10:00", "15:20"]}, "place": {"kind": "videregaende"}})["id"]
    kinder = b.save_person({"name": "Bo", "school": {"4": ["07:30", "16:00"]}, "place": {"kind": "barnehage"}})["id"]
    friday = date(2026, 9, 18)

    def day():
        return [(e["title"], e["people"], e["start"][11:16]) for e in b.school_events(friday, 1, OSLO)]
    assert day() == [("Skole", [lower], "08:30"), ("SFO", [lower], "14:00"), ("Skole", [upper], "10:00"), ("Barnehage", [kinder], "07:30")]
    b.add_free("Høstferie", "2026-09-18", None, [lower], "skolerute")
    assert ("Skole", [upper], "10:00") in day() and ("Høstferie", [lower], "") in day() and len(day()) == 3
    b.add_free("Høstferie", "2026-09-18", None, [upper], "skolerute")  # samme ferie for flere blir én linje
    assert b.add_free("Høstferie", "2026-09-18", None, [upper], "skolerute") is None and [f["people"] for f in b.free] == [[lower, upper]]
    b.free = []
    b.add_free("Fri", "2026-09-18", None)  # «alle» er alle på skolen, ikke barnehagen
    assert day() == [("Barnehage", [kinder], "07:30"), ("Fri", [lower, upper], "")]
    with pytest.raises(EngineError):
        b.save_person({"id": lower, "name": "Liv", "school": {"0": ["08:30", "14:00", "13:00"]}})


def test_messages_stay_until_midnight():
    b = board.Board()
    at = datetime(2026, 9, 17, 21, 30, tzinfo=OSLO)
    b.add_message(at, "I kveld", "Mamma")
    b.add_message(at, "I morgen", None, 2)
    assert [m["text"] for m in b.view(datetime(2026, 9, 17, 23, 59, tzinfo=OSLO))["messages"]] == ["I kveld", "I morgen"]
    assert [m["text"] for m in b.view(datetime(2026, 9, 18, 22, 0, tzinfo=OSLO))["messages"]] == ["I morgen"]


def test_waste_reminder_comes_once():
    b = board.Board()
    at = lambda h, m=0: datetime(2026, 9, 17, h, m, tzinfo=OSLO)  # noqa: E731
    assert not b.remind_due(at(19))
    b.set_remind({"on": True, "time": "19:00"})
    assert [b.remind_due(at(h)) for h in (18, 19, 21, 22)] == [False, True, True, False]
    b.remind["sent"] = "2026-09-17"
    assert not b.remind_due(at(19, 1)) and board.Board(b.dump()).remind == b.remind
    with pytest.raises(EngineError):
        b.set_remind({"on": True, "time": "kveld"})


def test_pictures_stay_inside_the_folder(tmp_path):
    pictures = importlib.import_module("fo_board.pictures")
    Image = pytest.importorskip("PIL.Image")
    import base64
    import io
    root, out = tmp_path / "familietavla", io.BytesIO()
    assert pictures.files(str(root)) == {}
    exif = Image.Exif()
    exif[0x0112] = 6  # kameraet lå på siden
    Image.new("RGB", (3000, 2000), "red").save(out, "JPEG", exif=exif)
    pictures.save(str(root), "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode())
    (tmp_path / "hemmelig.jpg").write_bytes(b"x")
    (root / "lenke.jpg").symlink_to(tmp_path / "hemmelig.jpg")
    (root / "notat.txt").write_text("x")
    (root / "egen.jpg").write_bytes(b"ikke et bilde")
    found = {Path(p).name: i for i, p in pictures.files(str(root)).items()}
    assert len(found) == 2 and "egen.jpg" in found
    own = next(i for n, i in found.items() if n.startswith("tavle-"))
    small = Image.open(io.BytesIO(pictures.read(pictures.files(str(root))[own], "liten")))
    assert small.size == (200, 300)  # snudd riktig vei og krympet
    assert pictures.read(str(root / "egen.jpg"), "vis") is None
    with pytest.raises(EngineError):
        pictures.remove(str(root), found["egen.jpg"])
    pictures.remove(str(root), own)
    pictures.remove(str(root), "../hemmelig")
    assert len(pictures.files(str(root))) == 1 and (tmp_path / "hemmelig.jpg").exists()
    for bad in ("", "data:image/jpeg;base64,PHNjcmlwdD4=", "data:text/html;base64,AAAA"):
        with pytest.raises(EngineError):
            pictures.save(str(root), bad)


def test_translation_of_notifications_and_errors():
    language = importlib.import_module("fo_board.language")
    t = language.Translator("en", "GBP")
    for nb, en in {
        "Alex har meldt ferdig: Mate katten": "Alex has finished: Mate katten",
        "Kl. 14:30. Belønning: +10 min, +5 kr.": "At 14:30. Reward: +10 min, +£5.",
        "Kl. 14:30. Belønning: +5 kr. Alex skriver: «Ferdig. Nå vil jeg ut!»": "At 14:30. Reward: +£5. Alex writes: “Ferdig. Nå vil jeg ut!”",
        "Matavfall og papp og papir hentes i morgen": "Food waste and paper and card collected tomorrow",
        "Det finnes allerede en som heter Ola.": "There is already someone called Ola.",
        "Får ikke kontakt med Entur nå. Prøv igjen om litt.": "Can't reach Entur right now. Try again in a moment.",
        "Har du gjort dette? Mum eller Dad ser på det og godkjenner. Du får penger først når de har sagt ja.": "Have you done this? Mum or Dad will check it and approve. You get money when they have said yes.",
        "Noe helt ukjent": "Noe helt ukjent", "Xbox godkjent økt": "Xbox approved session",
    }.items():
        assert t(nb) == en
    assert language.Translator("nb")("Tast PIN-koden") == "Tast PIN-koden"
    assert language.Translator("en", "USD", "US")("Restavfall hentes i morgen") == "Trash collected tomorrow"
    langs = language.available()
    assert langs == {"nb": "Norsk", "da": "Dansk", "en": "English"} and language.pick("auto", "da", langs) == "da"
    assert [language.pick(a, b, langs) for a, b in (("auto", "nn"), ("auto", "de"), ("nb", "en"), ("en", "nb"), (None, "no"))] == ["nb", "en", "nb", "en", "nb"]


def test_language_files_keep_every_placeholder():
    import json
    import re
    for path in (ROOT / "frontend/sprak").glob("*.json"):
        words = json.loads(path.read_text("utf-8"))
        assert len(words["_dager"]) == 7 and len(words["_mnd"]) == 12 and len(words["_kort"]) == 7
        for a, b in words.items():
            if not a.startswith("_"):
                assert sorted(re.findall(r"\{\d\}", a)) == sorted(re.findall(r"\{\d\}", b)), a


def test_danish():
    import json
    language = importlib.import_module("fo_board.language")
    t = language.Translator("da", "DKK", "DK")
    for nb, da in {
        "Alex har meldt ferdig: Dekke på bordet": "Alex har meldt færdig: Dække bord",
        "Kl. 14:30. Belønning: +10 min, +5 kr.": "Kl. 14:30. Belønning: +10 min, +5 kr.",
        "Matavfall og papp og papir hentes i morgen": "Madaffald og pap og papir hentes i morgen",
        "Har du gjort dette? Mor eller Far ser på det og godkjenner. Du får penger først når de har sagt ja.": "Har du gjort det? Mor eller Far ser på det og godkender. Du får først penge, når de har sagt ja.",
        "Feil PIN.": "Forkert PIN.", "Xbox godkjent økt": "Xbox godkendt tid",
    }.items():
        assert t(nb) == da
    en, da = (json.loads((ROOT / f"frontend/sprak/{x}.json").read_text("utf-8")) for x in ("en", "da"))
    assert set(en) - {"_land"} == set(da) - {"_land"}  # ingen setning mangler

    def keys(x, at=""):
        return {f"{at}/{k}" for k in x} | {y for k, v in x.items() if isinstance(v, dict) for y in keys(v, f"{at}/{k}")}
    assert keys(json.loads((ROOT / "translations/nb.json").read_text("utf-8"))) == keys(json.loads((ROOT / "translations/da.json").read_text("utf-8")))
    d = importlib.import_module("fo_board.doubles")
    for a, b in (("Skærtorsdag", "Skjærtorsdag"), ("Påskedag", "Første påskedag"), ("Anden påskedag", "Andre påskedag"), ("Pinsedag", "Første pinsedag"), ("2. juledag", "Andre juledag"), ("Juledag", "Første juledag"), ("Nytårsdag", "Første nyttårsdag"), ("Efterårsferie", "Høstferie")):
        assert d.day_key(a) == d.day_key(b), a
    g = importlib.import_module("fo_board.groceries")
    assert g.parse("400 g hakket oksekød") == ("Hakket oksekød", "400 g") and g.parse("2 dåser flåede tomater") == ("Flåede tomater", "2 dåser")
    assert [g.place(x)[0] for x in ("Rugbrød", "Letmælk", "Hakket oksekød", "Affaldsposer", "Tandpasta", "Fiskepinde", "Slik", "Bleer", "Danskvand", "Smør", "Løg", "Æg")] == [
        "brod", "kjol", "kjott", "hus", "pleie", "frys", "snacks", "barn", "drikke", "kjol", "frukt", "kjol"]


def test_english_groceries():
    g = importlib.import_module("fo_board.groceries")
    assert g.split("2 cans of tomatoes, bread and eggs") == ["2 cans of tomatoes", "bread", "eggs"]
    assert g.parse("2 cans of tomatoes") == ("Tomatoes", "2 cans")
    assert [g.place(x)[0] for x in ("Tomatoes", "Oat milk", "Chicken breast", "Bin bags", "Toothpaste", "Frozen pizza", "Washing powder", "Lettmelk", "Melkesjokolade", "Ris", "Is")] == [
        "frukt", "kjol", "kjott", "hus", "pleie", "frys", "hus", "kjol", "snacks", "torr", "frys"]


def test_open_holidays():
    school = importlib.import_module("fo_board.school")
    raw = [{"startDate": "2027-02-08", "endDate": "2027-02-12", "name": [{"language": "DE", "text": "Ferien"}, {"language": "EN", "text": "Spring Holidays"}]}, {"startDate": "2026-01-01", "endDate": "2026-01-05", "name": []}]
    assert school.read_open(raw, date(2026, 12, 27)) == [{"name": "Spring Holidays", "first": "2027-02-08", "last": "2027-02-12"}]
    assert "subdivisionCode" not in school.holidays("DE", "../x", date(2026, 12, 27))[2]["params"]


doubles, feed_mod, school_mod = (importlib.import_module(f"fo_board.{n}") for n in ("doubles", "feed", "school"))


def test_public_holidays():
    days = school_mod.public_holidays(2027)
    assert days["2027-03-26"] == "Langfredag" and days["2027-05-06"] == "Kristi himmelfartsdag" and days["2027-05-17"] == "Grunnlovsdagen og andre pinsedag"
    danish = school_mod.public_holidays(2027, "DK")
    assert danish["2027-03-25"] == "Skjærtorsdag" and len(danish) == 10 and not {"2027-05-01", "2027-05-17", "2027-04-23"} & {d for d, n in danish.items() if n != "Andre pinsedag"}
    assert school_mod.easter(2026) == date(2026, 4, 5) and school_mod.easter(2038) == date(2038, 4, 25)


def pupil(b, name="Alex", kind="barneskole"):
    return b.save_person({"name": name, "school": {str(d): ["08:30", "14:00"] for d in range(5)}, "place": {"kind": kind, "name": "Fjellhaug skole"}})["id"]


def test_school_is_closed_on_red_days_without_setup():
    b = board.Board()
    alex, sam = pupil(b), pupil(b, "Sam", "barnehage")
    assert [e["title"] for e in b.school_events(date(2027, 3, 26), 1, OSLO)] == ["Langfredag"]
    b.add_free("Påskeferie", "2027-03-22", "2027-03-26", [alex])
    assert sorted((e["title"], tuple(e["people"])) for e in b.school_events(date(2027, 3, 26), 1, OSLO)) == [("Langfredag", (alex, sam)), ("Påskeferie", (alex,))]
    b.add_free("17. mai", "2027-05-17", "2027-05-17", [alex])  # skoleruta har den også
    assert len(b.school_events(date(2027, 5, 17), 1, OSLO)) == 1
    assert [f["name"] for f in b.free_without_red()] == ["Påskeferie"]
    b.country = "SE"
    assert {e["title"] for e in b.school_events(date(2027, 5, 17), 1, OSLO)} == {"17. mai", "Barnehage"}


def whole(title, first, end, people=()):
    return {"title": title, "all_day": True, "start": first, "end": end, "people": list(people)}


def test_nothing_is_shown_twice():
    b = board.Board()
    alex, sam = pupil(b), pupil(b, "Sam", "barnehage")
    b.add_free("Høstferie", "2026-10-05", "2026-10-09", [alex])

    def show(first, days, *events):
        out, hidden = doubles.merge(list(events), b.school_events(first, days, OSLO), b.people)
        return sorted((e["title"], len(e["people"])) for e in out), hidden
    timed = {"all_day": False, "start": "2026-09-17T08:30:00+02:00", "end": "2026-09-17T14:00:00+02:00", "people": [alex]}
    for title in ("Skole", "Alex skole", "Skolen", "Fjellhaug skole", "Alex: på skolen"):
        assert show(date(2026, 9, 17), 1, {**timed, "title": title}) == ([("Barnehage", 1), ("Skole", 1)], [title])
    for title in ("Foreldremøte på skolen", "Skolekonsert", "Tannlege"):
        assert (title, 1) in show(date(2026, 9, 17), 1, {**timed, "title": title})[0]
    # ferien ligger i Google for hele uka, og på tavla for hver dag
    out, _ = show(date(2026, 10, 5), 5, whole("Høstferien", "2026-10-03", "2026-10-12", [sam]))
    assert out == [("Barnehage", 1)] * 5 + [("Høstferien", 2)]
    assert show(date(2027, 5, 17), 1, whole("17. mai", "2027-05-17", "2027-05-18"))[0] == [("17. mai", 0)]
    voksen = b.save_person({"name": "Kari"})["id"]
    assert ("Skole", 1) in show(date(2026, 9, 17), 1, {**timed, "title": "Skole", "people": [voksen]})[0]  # en voksen kan også gå på skole


def test_next_school_year_is_offered_once():
    b = board.Board()
    alex = pupil(b)
    old, new = {"name": "Høstferie", "first": "2026-10-05", "last": "2026-10-09"}, {"name": "Høstferie", "first": "2027-10-11", "last": "2027-10-15"}
    skipped = {"name": "Vinterferie", "first": "2027-02-22", "last": "2027-02-26"}
    b.add_free(**old, people=[alex])
    b.remember_school({"kind": "kommune", "place": "bergen", "label": "Bergen"}, [alex], [old, skipped])
    s = b.schools[0]
    assert not b.offer_school(s["id"], [old, skipped])
    assert b.offer_school(s["id"], [old, skipped, new]) and not b.offer_school(s["id"], [old, skipped, new])  # beskjed bare én gang
    assert b.answer_school(s["id"], True) == 1 and b.schools[0]["offer"] == [] and not b.offer_school(s["id"], [old, new])
    b.delete_person(alex)
    assert b.free == [] and not b.offer_school(s["id"], [new])


def test_feed():
    b = board.Board()
    b.set_feed({"on": True, "parts": ["skole", "tull"]})
    first = b.feed["token"]
    assert len(first) > 40 and b.feed["parts"] == ["skole"]
    b.set_feed({"on": True, "new": True})
    assert b.feed["token"] != first
    b.set_feed({"on": False})
    assert b.feed["token"] is None
    text = feed_mod.build("Tavla", [
        {"kind": "middag", "title": "Middag: Kjøttboller, saus; og " + "ø" * 60, "start": datetime(2026, 9, 17, 17, tzinfo=OSLO), "end": datetime(2026, 9, 17, 18, tzinfo=OSLO)},
        {"kind": "fri", "title": "Høstferie", **feed_mod.whole_days("2026-10-05", "2026-10-09")}], datetime(2026, 9, 17, tzinfo=OSLO))
    assert "DTSTART:20260917T150000Z" in text and "DTEND;VALUE=DATE:20261010" in text and "Kjøttboller\\, saus\\; og" in text
    assert all(len(x.encode()) <= 75 for x in text.split("\r\n")) and "ø" * 60 in text.replace("\r\n ", "")


def test_look_of_the_pages():
    old = importlib.import_module("fo_board.board").Board({})
    assert old.look(False) == "" and old.look(True) == "huset"  # uten tavle ser sidene ut som før en oppgradering
    old.set_look("dognet")
    old.set_kid_look("1", "fargene")
    assert old.look(False) == "dognet" and old.look(False, "1") == "fargene" and old.look(False, "2") == "dognet"
    again = type(old)(old.dump())
    assert again.look(False, "1") == "fargene"
    again.set_kid_look("1", "")
    assert again.look(False, "1") == "dognet"
    again.set_look("")
    assert again.look(True, "1") == "" and again.theme == "dognet"  # tavla beholder sitt
    for f in (lambda: again.set_look("x"), lambda: again.set_kid_look("1", "x")):
        with pytest.raises(EngineError):
            f()


def test_family_holiday_covers_the_school_holiday():
    people = [{"id": "a", "name": "Alex", "school": {"0": ["08:30", "14:00"]}}, {"id": "s", "name": "Sam", "school": {"0": ["08:30", "14:00"]}}]
    day = lambda title, who, **k: {"title": title, "people": who, "all_day": True, "start": "2026-12-28", "end": "2026-12-29", **k}  # noqa: E731
    names = lambda events, own: [(e["title"], e["people"]) for e in doubles.merge(events, own, people)[0]]  # noqa: E731
    assert names([day("Ferie", [])], [day("Juleferie", ["a", "s"])]) == [("Ferie", [])]
    assert names([day("Ferie!", ["a"])], [day("Juleferie", ["a", "s"])]) == [("Juleferie", ["a", "s"])]  # én rad med begge
    assert names([day("Ferie", ["a"], place="Hytta")], [day("Juleferie", ["a", "s"])]) == [("Ferie", ["a"]), ("Juleferie", ["s"])]
    assert names([day("Ferie", ["a", "p"])], [day("Juleferie", ["a", "s"])]) == [("Ferie", ["a", "p"]), ("Juleferie", ["s"])]
    long = {**day("Ferie", ["a"]), "start": "2026-12-25", "end": "2026-12-29"}  # helga står ikke i skoleruta
    got = doubles.merge([long], [day("Juleferie", ["a", "s"], start="2026-12-25", end="2026-12-26"), day("Juleferie", ["a", "s"])], people)[0]
    assert got[0]["skip"] == ["2026-12-25", "2026-12-28"] and [e["people"] for e in got[1:]] == [["a", "s"]] * 2
    assert names([day("Ferie", ["p"])], [day("Juleferie", ["a"])]) == [("Ferie", ["p"]), ("Juleferie", ["a"])]  # bare pappa har ferie
    assert names([day("Hyttetur", [])], [day("Juleferie", ["a"])]) == [("Hyttetur", []), ("Juleferie", ["a"])]
    assert names([day("Ferie", [])], [day("1. juledag", ["a"], red=True)]) == [("Ferie", []), ("1. juledag", ["a"])]


def test_only_text_becomes_a_dish():
    b = board.Board()
    b.set_dinner("2026-09-18", {"a": 1})
    assert not b.dishes and not b.dinners
    with pytest.raises(EngineError):
        b.save_dish(["Taco"], [])
    b.save_dish("Taco", ["Lefser", {"a": 1}, None])
    assert [d["items"] for d in b.dishes.values()] == [["Lefser"]]


def test_dinner_can_move_for_a_day_or_a_weekday():
    b = board.Board()
    at = lambda d: b.dinner_time(d, "17:00")  # noqa: E731
    b.set_dinner_time("2026-12-28", "18:30", False, "17:00")
    assert (at("2026-12-28"), at("2027-01-04"), at("2026-12-29")) == ("18:30", "17:00", "17:00")
    b.set_dinner_time("2026-12-29", "16:00", True, "17:00")  # hver tirsdag
    assert at("2026-12-29") == at("2027-01-05") == "16:00"
    b.set_dinner_time("2027-01-05", "17:00", False, "17:00")  # vanlig tid igjen
    assert at("2026-12-29") == "17:00" and not b.dinner_days
    again = board.Board(b.dump() if hasattr(b, "dump") else b.data())
    assert again.dinner_time("2026-12-28", "17:00") == "18:30"
    for bad in ("25:00", "7:00", "18.30", "<b>"):
        with pytest.raises(EngineError):
            b.set_dinner_time("2026-12-28", bad, False, "17:00")
    b.set_dinner("2026-12-28", "Taco")
    b.set_dinner("2026-12-28", "")
    assert at("2026-12-28") == "18:30"  # tiden står selv om retten byttes


def test_the_same_vegetable_on_the_right_shelf():
    g = importlib.import_module("fo_board.groceries")
    for section, names in {
        "frukt": "løk, rød paprika, grønn squash, tomat, frisk basilikum, frisk chili, hvitløk, aubergine, spring onions, stangselleri",
        "torr": "hermetiske tomater, chiliflakes, chiliflak, grønnsakskraft, kyllingbuljong, arborioris, tørket oregano, tørkede tomater, soltørkede tomater, hvitløkspulver, malt pepper, revet muskatnøtt, strøkavring, "
                "hakkede tomater, tørr makaroni, vegetable stock, chopped tomatoes, dried thyme, olivenolje, tomatpuré, mais på boks, havreflak",
        "frys": "frosne erter, frossen torskefilet, frozen spinach, vaniljeis", "kjol": "kremost naturell, revet ost, ricotta, egg, 2 eggeplommer",
        "kjott": "kylling lårfilet, torskefilet, kjøttdeig, laksefilet, ground beef", "hus": "vaskemiddel, bakepapir", "annet": "skruer",
    }.items():
        for n in names.split(", "):
            assert g.place(n)[0] == section, (n, g.place(n))


def test_a_holiday_can_leave_the_countdown():
    days = [{"id": str(n), "name": name, "first": a, "last": b, "people": []} for n, (name, a, b) in enumerate((("Vinterferie", "2027-02-22", "2027-02-26"), ("Vinterferie", "2027-02-22", "2027-02-26"), ("Påskeferie", "2027-03-22", "2027-03-29")))]
    b, today = board.Board({"free": days}), date(2026, 12, 28)
    b.add_countdown("Tur", "2027-01-10", today)
    names = lambda: [c["name"] for c in b.next_up(today)]  # noqa: E731
    assert names() == ["Tur", "Vinterferie", "Påskeferie"]
    b.delete_countdown(b.next_up(today)[1]["id"])
    assert names() == ["Tur", "Påskeferie"] and len(b.free) == 3 and b.count_view(today) == {"auto": True, "hidden": 1}
    b = board.Board({**b.dump(), "free": [{**f, "id": "ny" + f["id"]} for f in days]})  # skoleruta hentet på nytt
    assert names() == ["Tur", "Påskeferie"]
    b.set_count(False)
    assert names() == ["Tur"]
    b.set_count(True)
    b.set_count()
    b.delete_countdown(b.next_up(today)[0]["id"])
    assert names() == ["Vinterferie", "Påskeferie"]


def test_a_birthday_that_has_been_counts_to_the_next_one():
    b, today = board.Board(), date(2026, 12, 28)
    assert b.add_countdown("Emma fyller 5", "2026-05-03", today) == "2027-05-03"
    assert b.add_countdown("Farmor", "1955-12-29", today) == "2026-12-29"
    assert b.add_countdown("Skuddårsbarn", "2024-02-29", today) == "2027-02-28"
    assert b.add_countdown("Fest", "2026-12-28", today) == "2026-12-28"
    assert [(c["name"], c["days"]) for c in b.next_up(today)][:2] == [("Fest", 0), ("Farmor", 1)]
    b.view(datetime(2026, 12, 29, 12, tzinfo=OSLO))
    assert [c["name"] for c in b.countdowns] == ["Emma fyller 5", "Farmor", "Skuddårsbarn"]


def rir_page(days):
    """Slik RIR svarer: et stykke av nettsiden."""
    row = lambda d, names: '<div class="collectionCalendar__fraction-details">' + "".join(f'<span class="collectionCalendar__fraction-text">\n {", " if n else ""}{x} </span>' for n, x in enumerate(names)) + f'</div> <div class="collectionCalendar__date-text">{d:%d.%m.%y}</div>'  # noqa: E731
    return '<section class="collectionCalendar"><h2 id="collection-days"></h2><div>' + ("".join(row(d, n) for d, n in days) or "Ingen resultater funnet") + "</div></section>"


def test_waste_from_rir():
    import asyncio
    import json as j
    ident, today = "15060870000010000000", date(2026, 12, 29)
    assert waste.source_of(ident) == "rir" and waste.source_of("0a1b2c3d-0000-4000-8000-000000000000") == "trv"
    assert waste.read_rir_search({"Options": [{"Id": ident, "Text": "Storgata 1, Molde"}, {"Id": "x/../y", "Text": "Feil"}], "TotalHits": 2}) == [{"id": ident, "name": "Storgata 1, Molde"}]
    assert waste.read_rir_search({"Options": []}) == waste.read_rir_search(None) == []
    assert waste.read_rir_days(rir_page([(date(2027, 1, 11), ["Restavfall", "Papir"])])) == [{"date": "2027-01-11", "name": "Papir"}, {"date": "2027-01-11", "name": "Restavfall"}]
    with pytest.raises(EngineError):
        waste.read_rir_days("<html>Vedlikehold</html>")

    def plan(true_days):
        asked = []

        async def ask(request):
            q = j.loads(request[2]["params"]["date"])
            a, b = date.fromisoformat(q["dateFrom"]), date.fromisoformat(q["date"])
            asked.append((a, b))
            assert (b - a).days <= 56  # lange perioder kan hoppe over en dag
            hit = [d for d in true_days if a <= d <= b]
            return rir_page([(d, ["Restavfall"]) for d in hit[:2]] if len(hit) > 1 else [])  # høyst to, og ingenting når det er én
        got = asyncio.run(waste.rir_plan(ident, today, ask))
        return [date.fromisoformat(x["date"]) for x in got], len(asked)
    for step in (7, 14, 21, 28):
        days = [date(2027, 1, 11) + timedelta(days=step * n) for n in range(30)]
        got, asked = plan(days)
        assert got == [d for d in days if d <= today + timedelta(days=90)] and asked <= 16, step
    assert plan([])[0] == []
    uneven = [date(2026, 12, 30), date(2027, 1, 4), date(2027, 1, 5), date(2027, 2, 10), date(2027, 3, 20), date(2027, 3, 29), date(2027, 4, 20)]
    assert plan(uneven)[0] == uneven[:5] + [date(2027, 3, 29)]


def test_week_plans():
    import base64
    import io
    b = board.Board({"people": [{"id": "a", "name": "Alex"}, {"id": "s", "name": "Sam"}]})
    today = date(2026, 9, 17)
    one = b.save_plan("a", "2026-09-17", 2, today)
    assert one["week"] == "2026-09-14" and b.plans == [one]  # alltid mandagen
    two = b.save_plan("a", "2026-09-14", 1, today)
    assert b.plans == [two]  # en ny tar plassen til den gamle
    always, coming = b.save_plan("a", None, 1, today), b.save_plan("a", "2026-09-21", 1, today)
    b.save_plan("s", "2026-09-14", 1, today)
    for bad in (("x", None, 1), ("a", None, 0), ("a", None, 9), ("a", "2027-09-14", 1), ("a", "tull", 1)):
        with pytest.raises(EngineError):
            b.save_plan(*bad, today)
    assert len(b.plans) == 4
    b.tidy_plans(date(2026, 9, 20))
    assert len(b.plans) == 4  # gjelder ut søndagen
    b.tidy_plans(date(2026, 9, 21))
    assert b.plans == [always, coming]
    assert [p["id"] for p in b.view(datetime(2026, 9, 21, 8, tzinfo=OSLO))["plans"]] == [coming["id"], always["id"]]
    old = {"id": "gammel", "person": "s", "week": None, "pages": 1}  # lagret før månedsplanene kom
    b.plans.append(old)
    late = date(2026, 12, 29)
    now, ahead = b.save_plan("s", None, 1, late, "2026-12"), b.save_plan("s", "2026-12-28", 1, late, "2027-01")
    assert (now["month"], now["week"], ahead["month"], ahead["week"]) == ("2026-12", None, "2027-01", None)
    again = b.save_plan("s", None, 2, late, "2026-12")
    assert now not in b.plans and again in b.plans and old in b.plans  # bytter bare ut den samme måneden
    for bad in ("2026-11", "2027-04", "2026-13", "tull"):
        with pytest.raises(EngineError):
            b.save_plan("s", None, 1, late, bad)
    b.tidy_plans(date(2026, 12, 31))
    assert again in b.plans
    b.tidy_plans(date(2027, 1, 1))
    assert again not in b.plans and ahead in b.plans and old in b.plans
    assert [p["id"] for p in b.view(datetime(2027, 1, 1, 8, tzinfo=OSLO))["plans"]][0] == ahead["id"]
    b.delete_plan(coming["id"])
    b.delete_person("s")
    b.delete_person("a")
    assert b.plans == []

    pictures = importlib.import_module("fo_board.pictures")
    image = pytest.importorskip("PIL.Image")
    raw = io.BytesIO()
    image.new("RGB", (3000, 4000), "white").save(raw, "JPEG")
    small = pictures.page("data:image/jpeg;base64," + base64.b64encode(raw.getvalue()).decode())
    assert max(image.open(io.BytesIO(small)).size) == 2200
    for bad in (None, "", "data:image/png;base64,AAAA", "data:image/jpeg;base64,AAAA", "data:image/jpeg;base64,/9j/4AAQ"):
        with pytest.raises(EngineError):
            pictures.page(bad)


def test_waste_from_sensors():
    from datetime import timedelta as td, timezone
    today, oslo = date(2027, 1, 2), timezone(td(hours=1))
    read = lambda s, unit=None, us=False: waste.read_state(s, today, oslo, unit, us)
    for text in ("2027-01-06 00:00:00", "2027-01-06", "2027-01-06T07:00:00", "06.01.2027", "6.1.2027", "06/01/2027", "2027-01-05T23:00:00+00:00", "2027-01-06T00:00:00+01:00"):
        assert read(text) == "2027-01-06", text
    assert read("01/06/2027", us=True) == "2027-01-06" and read("06.01.2027", us=True) == "2027-01-06"
    assert read("4", "days") == read("4.0", "d") == read("4") == read("4", "dager") == "2027-01-06" and read("0", "days") == "2027-01-02"
    for bad in ("", None, "unknown", "-1", "31.02.2027", "2027-13-01", "2027-01-06x", "snart", "4.5"):
        assert read(bad) is None, bad
    assert read("4", "kg") is None and read("20270106") is None
