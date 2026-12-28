"""Barn med to hjem: annenhver uke, annenhver helg og unntak."""
import importlib
from datetime import date, datetime, time, timedelta

import pytest
from test_board import OSLO, EngineError, board
from test_trips import event

stay = importlib.import_module("fo_board.stay")
trips = importlib.import_module("fo_board.trips")
TODAY = date(2026, 12, 28)  # mandag i uke 53


def person(**plan):
    return {"id": "a", "name": "Alex", "stay": stay.read(plan, None)}


def spans(p, first, last):
    days = [first + timedelta(days=n) for n in range((last - first).days + 1)]
    return [d.isoformat()[5:] for d in days if stay.here(p, d) and not (stay.here(p, d - timedelta(days=1)) and stay.here(p, d + timedelta(days=1)))]


def test_even_weeks_with_sunday_and_monday_handover():
    p = person(kind="uker", even=True, day=6)
    assert spans(p, date(2026, 12, 1), date(2027, 1, 30)) == ["12-06", "12-13", "12-20", "12-27", "01-10", "01-17", "01-24"]
    assert stay.here(p, date(2026, 12, 20)) and stay.here(p, date(2026, 12, 27)) and not stay.here(p, TODAY)  # uke 52, fra søndag til søndag
    assert stay.back(p, TODAY) == date(2027, 1, 10)  # uke 2 begynner mandag 11., og byttet er søndagen før
    p = person(kind="uker", even=True, day=0)
    assert stay.here(p, TODAY) and not stay.here(p, date(2026, 12, 29)) and stay.back(p, TODAY + timedelta(days=1)) == date(2027, 1, 11)
    assert stay.periods(p, date(2026, 12, 30), 2) == [{"first": "2027-01-11", "last": "2027-01-18"}, {"first": "2027-01-25", "last": "2027-02-01"}]


def test_two_odd_weeks_in_a_row():
    p = person(kind="uker", even=False, day=0)
    assert stay.here(p, date(2027, 1, 3)) and stay.here(p, date(2027, 1, 5)) and stay.periods(p, TODAY, 1) == [{"first": "2026-12-28", "last": "2027-01-11"}]
    assert stay.two_odd(p, TODAY) and not stay.two_odd(p, date(2027, 6, 1))


def test_every_other_weekend_and_a_fixed_day():
    p = person(kind="helger", even=True, day=4, until=6, extra=[2])
    here = [d for n in range(14) if stay.here(p, d := date(2027, 1, 11) + timedelta(days=n))]
    assert here == [date(2027, 1, d) for d in (13, 15, 16, 17, 20)]
    p = person(kind="helger", even=True, day=4, until=7)
    assert stay.here(p, date(2027, 1, 18)) and not stay.here(p, date(2027, 1, 19))


def test_exceptions_go_first():
    b = board.Board({"people": [{"id": "a", "name": "Alex"}]})
    b.set_stay("stay", {"id": "a", "kind": "uker", "even": True, "day": 0}, TODAY)
    p = b.people[0]
    b.set_stay("stay/swap", {"id": "a", "first": "2026-12-30", "last": "2027-01-02", "here": True}, TODAY)
    b.set_stay("stay/swap", {"id": "a", "first": "2027-01-12", "last": "2027-01-13", "here": False}, TODAY)
    assert stay.here(p, date(2026, 12, 31)) and not stay.here(p, date(2027, 1, 3)) and not stay.here(p, date(2027, 1, 12)) and stay.here(p, date(2027, 1, 14))
    b.set_stay("stay", {"id": "a", "kind": None}, TODAY)  # hele tiden, men unntakene står
    assert stay.here(p, date(2027, 1, 3)) and not stay.here(p, date(2027, 1, 12))
    for s in list(p["stay"]["swaps"]):
        b.set_stay("stay/swap/delete", {"id": "a", "swap": s["id"]}, TODAY)
    assert p["stay"] is None
    for body in ({"first": "x", "last": "2027-01-01"}, {"first": "2027-01-05", "last": "2027-01-01"}, {"first": "2026-01-01", "last": "2026-01-02"}, {"first": "2026-12-28", "last": "2027-12-28"}):
        with pytest.raises(EngineError):
            b.set_stay("stay/swap", {"id": "a", **body}, TODAY)
    for body in ({"kind": "uker", "day": 9}, {"kind": "helger", "day": 0}, {"kind": "uker"}):
        with pytest.raises(EngineError):
            b.set_stay("stay", {"id": "a", **body}, TODAY)
    with pytest.raises(EngineError):
        b.set_stay("stay", {"id": "z", "kind": "uker", "day": 0}, TODAY)


def test_the_board_when_the_child_is_away():
    b = board.Board({"people": [{"id": "a", "name": "Alex", "kid": "1", "school": {str(d): ["08:00", "14:00"] for d in range(5)}}, {"id": "m", "name": "Mamma"}]})
    b.save_remember({"text": "Gymtøy", "person": "a", "days": [0, 1, 2, 3, 4]})
    b.set_stay("stay", {"id": "a", "kind": "uker", "even": True, "day": 0}, TODAY)
    ev = b.school_events(date(2027, 1, 4), 21, OSLO)
    assert [e["start"][:10] for e in ev if e.get("school")][:2] == ["2027-01-11", "2027-01-12"]
    assert [(e["title"], e["start"]) for e in ev if e.get("swap")] == [("Alex kommer hit", "2027-01-11"), ("Alex drar herfra", "2027-01-18")]
    assert b.pack(date(2027, 1, 6)) == [] and len(b.pack(date(2027, 1, 13))) == 1
    borte, her = event("Fotball", ["a"], 18, day=date(2027, 1, 6), repeats=True), event("Fotball", ["a"], 18, day=date(2027, 1, 13))
    trips.save(b, {**her, "walk": 20, "bring": []})
    out = trips.add(b, [borte, her, event("Tur", ["a", "m"], 10, day=date(2027, 1, 6))], [])
    assert "trip" not in out[0] and out[1]["trip"]["leave"]
    trips.set_driver(b, {**borte, "who": "m"})  # noen her kjører likevel
    assert trips.add(b, [borte], [])[0]["trip"]["who"] == "m"
    assert set(stay.away(b.people[0], date(2027, 1, 4), 9)) == {f"2027-01-{d:02}" for d in range(4, 11)} and stay.away(b.people[1], TODAY, 9) == {}


def test_a_show_is_for_both_parents():
    b = board.Board({"people": [{"id": "a", "name": "Alex", "school": {"2": ["08:00", "14:00"]}}, {"id": "m", "name": "Mamma"}]})
    b.set_stay("stay", {"id": "a", "kind": "uker", "even": True, "day": 0}, TODAY)
    doubles = importlib.import_module("fo_board.doubles")
    for title in ("Juleavslutning", "Forestilling på skolen", "Alex: Sommeravslutning"):
        e = event(title, ["a"], 17, day=date(2027, 1, 6))  # ikke her den uka
        trips.save(b, {**e, "walk": 15, "bring": []})
        out, hidden = doubles.merge([e], b.school_events(date(2027, 1, 4), 14, OSLO), b.people)
        assert not hidden and next(x for x in trips.add(b, out, []) if x["title"] == title)["trip"]["leave"]


def test_from_one_home_to_school_and_to_the_other():
    p = {**person(kind="uker", even=True, day=0), "school": {str(d): ["08:30", "14:00", "16:30"] for d in range(5)}}
    comes, leaves = date(2027, 1, 11), date(2027, 1, 18)
    at = lambda d, h: stay.here_at(p, d, time(h))  # noqa: E731
    assert not at(comes, 7) and not at(comes, 15) and at(comes, 17) and at(date(2027, 1, 13), 7)
    assert at(leaves, 7) and not at(leaves, 10) and not at(leaves, 17)
    assert stay.away_now(p, datetime(2027, 1, 11, 9)) == {"2027-01-11": "2027-01-11"} and stay.away_now(p, datetime(2027, 1, 18, 9)) == {"2027-01-18": "2027-01-25"}
    assert stay.away_now(p, datetime(2027, 1, 18, 7)) == {}
    b = board.Board({"people": [p]})
    b.save_remember({"text": "Gymtøy", "person": "a", "days": [0]})
    assert b.pack(comes) == [] and len(b.pack(leaves)) == 1
    morgen = [{**event("Skole", ["a"], 8.5, day=d, school=True)} for d in (comes, leaves)]
    trips.save(b, {**morgen[0], "walk": 15, "bring": []})
    assert ["trip" in e for e in trips.add(b, morgen, [])] == [False, True]
    p["stay"] = stay.read({"kind": "uker", "even": True, "day": 6, "at": "17:00"}, None)
    assert not stay.here_at(p, date(2027, 1, 10), time(16)) and stay.here_at(p, date(2027, 1, 10), time(18)) and stay.here_at(p, date(2027, 1, 17), time(16))
    with pytest.raises(EngineError):
        stay.read({"kind": "uker", "day": 0, "at": "25:00"}, None)
