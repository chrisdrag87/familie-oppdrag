"""Prøver oppgavene til de voksne: når de skal gjøres, hva som blir liggende, og at et trykk kan angres."""
import importlib
import sys
import types
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
pkg = types.ModuleType("fo_adults")
pkg.__path__ = [str(ROOT)]
sys.modules["fo_adults"] = pkg
adults = importlib.import_module("fo_adults.adults")
engine = importlib.import_module("fo_adults.engine")
history = importlib.import_module("fo_adults.history")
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
    assert s == {"on": True, "off": ["far"], "log": True} and adults.view([], s, PEOPLE, MON)["who"] == ["mor"]
    assert adults.settings(s, {"on": False}, PEOPLE) == {"on": False, "off": ["far"], "log": True}  # valgene står når det slås på igjen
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


def press(tasks, log, ident, on, by, day, hour=12):
    """Det hub.py gjør når noen trykker."""
    now = datetime(day.year, day.month, day.day, hour, 5, tzinfo=timezone(timedelta(hours=1)))
    if t := adults.tick(tasks, ident, on, by, PEOPLE, day):
        history.append(str(log), [adults.event(t["id"], t["text"], t["by"], bool(t["at"]), now)])


def done(log, people=PEOPLE, limit=100):
    return [(x["ts"][:10], x["text"], x["by"]) for x in adults.history(history.read(str(log)), people, limit)["done"]]


def test_history_outlives_the_task(tmp_path):
    l, log = [], tmp_path / "familie_oppdrag/historikk-voksne.jsonl"  # mappen finnes ikke ennå
    assert adults.history(history.read(str(log)), PEOPLE, 100) == {"done": [], "more": False}
    once = adults.save(l, {"text": "Bestille time", "person": "mor"}, PEOPLE, MON)
    daily = adults.save(l, {"text": "Lufte hunden", "days": range(7)}, PEOPLE, MON)
    press(l, log, once["id"], True, "mor", MON, 9)
    press(l, log, daily["id"], True, "far", MON, 10)
    press(l, log, daily["id"], True, "mor", MON, 11)  # to trykk teller én gang
    l = adults.tidy(l, MON + timedelta(days=1))
    adults.save(l, {"id": daily["id"], "text": "Gå tur", "days": range(7)}, PEOPLE, MON)
    press(l, log, daily["id"], True, "alex", MON + timedelta(days=1))  # et barn står ikke som den som gjorde det
    l = []
    assert done(log) == [("2026-12-08", "Gå tur", None), ("2026-12-07", "Lufte hunden", "far"), ("2026-12-07", "Bestille time", "mor")]
    assert adults.history(history.read(str(log)), PEOPLE, 100)["done"][-1] == {"ts": "2026-12-07T09:05:00+01:00", "text": "Bestille time", "by": "mor"}
    assert done(log, PEOPLE[1:])[-1] == ("2026-12-07", "Bestille time", None)  # mor er slettet
    assert done(log, limit=2) == done(log)[:2]
    assert [adults.history(history.read(str(log)), PEOPLE, n)["more"] for n in (2, 3)] == [True, False]


def test_undone_is_not_in_the_history(tmp_path):
    l, log = [], tmp_path / "h.jsonl"
    a, b = (adults.save(l, {"text": x, "days": range(7)}, PEOPLE, MON)["id"] for x in ("A", "B"))
    press(l, log, a, True, "mor", MON)
    press(l, log, b, True, "far", MON)
    press(l, log, a, False, "far", MON)
    assert done(log) == [("2026-12-07", "B", "far")]
    press(l, log, a, True, "far", MON, 20)
    press(l, log, a, False, "mor", MON + timedelta(days=1))  # i går kan ikke angres
    assert done(log) == [("2026-12-07", "A", "far"), ("2026-12-07", "B", "far")]


def test_history_with_old_tasks(tmp_path):
    """Krysset av før historikken kom, og angret etterpå: dagen før skal ikke forsvinne."""
    log, day = tmp_path / "h.jsonl", MON + timedelta(days=1)
    l = [{"id": "a", "text": "A", "person": None, "days": [0, 1, 2, 3, 4, 5, 6], "date": None, "since": "2026-12-01", "last": day.isoformat(), "at": day.isoformat(), "by": "mor", "prev": MON.isoformat()}]
    history.append(str(log), [adults.event("a", "A", "far", True, datetime(2026, 12, 7, 12))])
    press(l, log, "a", False, "mor", day)
    assert done(log) == [("2026-12-07", "A", "far")] and l[0]["last"] == MON.isoformat()


def test_broken_lines_are_skipped(tmp_path):
    log = tmp_path / "h.jsonl"
    good = adults.event("a", "Måke snø", "mor", True, datetime(2026, 12, 7, 12))
    history.append(str(log), [good])
    with open(log, "ab") as f:
        f.write('{"ts": "2026-12-07T12:00:00", "text": "Må'.encode()[:-1] + b'\n\n5\nnull\n{}\n{"type": "adult_done", "ts": "i dag", "task": "a", "text": "B", "by": null}\n')
    history.append(str(log), [{**good, "text": "Strø", "by": ["mor"]}, {**good, "text": "Salte"}, {**good, "type": "noe_nytt"}])
    assert done(log) == [("2026-12-07", "Salte", "mor"), ("2026-12-07", "Måke snø", "mor")]


def test_the_history_can_be_turned_off():
    old = {"on": True, "off": []}  # lagret før valget kom
    assert adults.settings(old, {}, PEOPLE)["log"] and adults.view([], old, PEOPLE, MON)["log"]
    off = adults.settings(old, {"log": False}, PEOPLE)
    assert off == {"on": True, "off": [], "log": False} and not adults.view([], off, PEOPLE, MON)["log"]
    assert not adults.settings(off, {"off": ["mor"]}, PEOPLE)["log"]
