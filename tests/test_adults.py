"""Prøver oppgavene til de voksne: når de skal gjøres, hva som blir liggende, og at et trykk kan angres."""
import importlib
import sys
import types
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
pkg = types.ModuleType("fo_adults")
pkg.__path__ = [str(ROOT)]
sys.modules["fo_adults"] = pkg
adults = importlib.import_module("fo_adults.adults")
engine = importlib.import_module("fo_adults.engine")
PEOPLE = [{"id": "mor"}, {"id": "far"}, {"id": "alex", "kid": "1"}, {"id": "noor", "school": {"0": []}}]
MON = date(2026, 12, 7)
ON = {"on": True, "off": []}


def seen(tasks, day):
    v = adults.view(tasks, ON, PEOPLE, day)
    return [(t["text"], t["day"], t["late"], t["done"]) for t in v["tasks"]]


def test_off_until_the_family_turns_it_on():
    assert adults.view([], adults.SETTINGS, PEOPLE, MON) is None
    assert adults.view([], ON, PEOPLE, MON)["who"] == ["mor", "far"]
    s = adults.settings(adults.SETTINGS, {"on": True, "off": ["far", "alex"]}, PEOPLE)
    assert s == {"on": True, "off": ["far"]} and adults.view([], s, PEOPLE, MON)["who"] == ["mor"]
    assert adults.settings(s, {"on": False}, PEOPLE) == {"on": False, "off": ["far"]}  # valgene står når det slås på igjen
    assert adults.view([], ON, PEOPLE[2:], MON) is None


def test_once():
    l = []
    t = adults.save(l, {"text": " Bestille   time ", "person": "mor", "date": "2026-12-09"}, PEOPLE, MON)
    assert seen(l, MON) == [("Bestille time", 2, None, False)]
    assert seen(l, MON + timedelta(days=4)) == [("Bestille time", 0, "2026-12-09", False)]  # blir liggende
    late = MON + timedelta(days=4)
    adults.tick(l, t["id"], True, "far", PEOPLE, late)
    assert seen(l, late) == [("Bestille time", 0, None, True)] and adults.view(l, ON, PEOPLE, late)["tasks"][0]["by"] == "far"
    adults.tick(l, t["id"], False, "far", PEOPLE, late)
    assert seen(l, late) == [("Bestille time", 0, "2026-12-09", False)]
    adults.tick(l, t["id"], True, "far", PEOPLE, late)
    assert adults.tidy(l, late) and not adults.tidy(l, late + timedelta(days=1))


def test_every_week():
    l = []
    t = adults.save(l, {"text": "Støvsuge", "days": [3], "person": None}, PEOPLE, MON)
    assert seen(l, MON) == [("Støvsuge", 3, None, False)]
    assert seen(l, MON + timedelta(days=4)) == [("Støvsuge", 0, "2026-12-10", False)]
    assert seen(l, MON + timedelta(days=10)) == [("Støvsuge", 0, None, False)]  # neste torsdag tar over
    adults.tick(l, t["id"], True, "mor", PEOPLE, MON)  # gjort før tiden
    assert seen(l, MON) == [("Støvsuge", 3, None, True)]
    assert seen(l, MON + timedelta(days=1)) == [] and seen(l, MON + timedelta(days=4)) == [("Støvsuge", 6, None, False)]
    adults.tick(l, t["id"], False, "mor", PEOPLE, MON)
    assert seen(l, MON) == [("Støvsuge", 3, None, False)]
    assert adults.tidy(l, MON + timedelta(days=60)) == l


def test_every_day_and_changes():
    l = []
    t = adults.save(l, {"text": "Lufte hunden", "days": range(7)}, PEOPLE, MON)
    adults.tick(l, t["id"], True, "mor", PEOPLE, MON)
    adults.tick(l, t["id"], True, "far", PEOPLE, MON)  # to trykk teller én gang
    assert seen(l, MON) == [("Lufte hunden", 0, None, True)] and seen(l, MON + timedelta(days=1)) == [("Lufte hunden", 0, None, False)]
    adults.save(l, {"id": t["id"], "text": "Gå tur", "days": range(7)}, PEOPLE, MON)
    assert seen(l, MON) == [("Gå tur", 0, None, True)]  # nytt navn, samme dag
    adults.save(l, {"id": t["id"], "text": "Gå tur", "days": [], "date": "2026-12-08"}, PEOPLE, MON)
    assert seen(l, MON) == [("Gå tur", 1, None, False)] and len(l) == 1


def test_people():
    l = []
    adults.save(l, {"text": "A", "person": "mor"}, PEOPLE, MON), adults.save(l, {"text": "B", "person": "alex"}, PEOPLE, MON)
    assert [t["person"] for t in l] == ["mor", None]  # barn har oppdrag, ikke oppgaver
    adults.tick(l, l[1]["id"], True, "mor", PEOPLE, MON)
    left = adults.forget(l, "mor")
    assert [t["text"] for t in left] == ["B"] and left[0]["by"] is None
    for bad in ({"text": " "}, ):
        with pytest.raises(engine.EngineError):
            adults.save(l, bad, PEOPLE, MON)
    with pytest.raises(engine.EngineError):
        adults.tick(l, "finnes ikke", True, "mor", PEOPLE, MON)
