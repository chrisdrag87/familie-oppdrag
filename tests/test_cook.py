"""Varselet til den som lager mat, og merkedagene."""
import importlib
import sys
import types
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

pkg = types.ModuleType("fo_cook")
pkg.__path__ = [str(Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag")]
sys.modules["fo_cook"] = pkg
cook, board, school, doubles = (importlib.import_module(f"fo_cook.{x}") for x in ("cook", "board", "school", "doubles"))
OSLO = ZoneInfo("Europe/Oslo")
DINNER = {"dish": "a", "name": "Fiskegrateng", "cook": "Pappa"}


def at(clock):
    return datetime.fromisoformat(f"2026-12-28T{clock}:00").replace(tzinfo=OSLO)


def test_told_once_ten_minutes_before():
    s = {"on": True, "lead": 10, "sent": None, "again": None}
    due = lambda t, d=DINNER, eat="17:15", m=50: cook.due(s, at(t), d, eat, m)  # noqa: E731
    assert due("16:14") is None
    key = due("16:15")
    assert key and due("16:25") and due("16:39") and due("16:40") is None  # for sent etter en omstart
    s["sent"] = key
    assert due("16:20") is None
    assert due("16:20", eat="17:20")  # flyttet, så det varsles på nytt
    assert due("16:20", {**DINNER, "cook": "Mamma"})
    s["again"] = at("16:26").isoformat()
    assert due("16:25") is None and due("16:26") == key and due("17:15") is None
    assert due("16:20", m=None) is None and due("16:20", None) is None
    s["on"] = False
    assert due("16:26") is None


def test_own_time_beats_the_recipe():
    b = board.Board()
    d = b.save_dish("Lasagne", [])
    assert b.dish_minutes(d["id"]) is None
    b.recipes[d["id"]] = {"minutes": 60}
    assert b.dish_minutes(d["id"]) == 60
    b.set_minutes(d["id"], 90)
    assert b.dish_minutes(d["id"]) == 90
    b.set_minutes(d["id"], 0)  # tilbake til oppskriften
    assert b.dish_minutes(d["id"]) == 60


def test_marked_days():
    no = school.marked_days(2026)
    assert no["2026-12-31"] == "Nyttårsaften" and no["2026-02-08"] == "Morsdag" and no["2026-11-08"] == "Farsdag" and no["2026-11-29"] == "1. søndag i advent"
    assert school.marked_days(2026, "GB")["2026-03-15"] == "Morsdag" and school.marked_days(2026, "US")["2026-06-21"] == "Farsdag"
    assert list(school.marked_days(2026, "JP")) == ["2026-12-31"]
    for year in range(2025, 2045):
        assert all(date.fromisoformat(d).year == year for d in school.marked_days(year))


def test_marked_days_on_the_board():
    b = board.Board()
    b.save_person({"name": "Mamma"})
    days = lambda: {e["start"]: e["title"] for e in b.school_events(date(2026, 12, 28), 7, OSLO)}  # noqa: E731
    assert days() == {"2026-12-31": "Nyttårsaften", "2027-01-01": "Første nyttårsdag"}
    own = [{"title": "New Year's Eve", "people": [], "all_day": True, "start": "2026-12-31", "end": "2027-01-01"}]
    assert [e["title"] for e in doubles.merge(own, b.school_events(date(2026, 12, 31), 1, OSLO), b.people)[0]] == ["New Year's Eve"]  # ikke to ganger
    off = {**own[0], "title": "Fri"}
    assert [e["title"] for e in doubles.merge([off], b.school_events(date(2026, 12, 31), 1, OSLO), b.people)[0]] == ["Fri", "Nyttårsaften"]
    b.marks = False
    assert "2026-12-31" not in days()
    assert board.Board(b.dump()).marks is False
