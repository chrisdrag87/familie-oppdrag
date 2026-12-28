"""Prøver hvem som kjører, og når familien må gå."""
import importlib
from datetime import date, datetime, timedelta

import pytest
from test_board import OSLO, EngineError, board

trips = importlib.import_module("fo_board.trips")
DAY = date(2026, 9, 17)
NOW = datetime(2026, 9, 17, 16, 0, tzinfo=OSLO)


def family():
    b = board.Board()
    b.people = [{"id": "m", "name": "Mamma"}, {"id": "p", "name": "Pappa"}, {"id": "a", "name": "Alex", "kid": "1"}, {"id": "s", "name": "Sam", "school": {"3": ["08:00", "15:00"]}}]
    return b


def event(title, people, hour, length=1.0, place=None, day=DAY, **more):
    at = datetime(day.year, day.month, day.day, tzinfo=OSLO) + timedelta(hours=hour)
    return {"id": title, "title": title, "people": people, "all_day": False, "start": at.isoformat(), "end": (at + timedelta(hours=length)).isoformat(), "place": place, **more}


def test_what_the_family_decides_lasts_every_week():
    b, now, later = family(), event("Fotball", ["a"], 18), event("fotball ", ["a"], 18, day=DAY + timedelta(days=7))
    trips.save(b, {**now, "walk": 25, "bring": ["Fotballsko", " Vannflaske", "Fotballsko", ""]})
    trips.set_driver(b, {**now, "who": "p"})
    first, second = trips.add(b, [now, later], [])
    assert first["trip"]["leave"] == "2026-09-17T17:35:00+02:00" and [x["text"] for x in first["trip"]["bring"]] == ["Fotballsko", "Vannflaske"]
    assert (first["trip"]["who"], first["trip"]["name"], first["trip"]["need"]) == ("p", "Pappa", True)
    assert second["trip"]["who"] is None and second["trip"]["leave"].startswith("2026-09-24T17:35")
    assert "trip" not in trips.add(b, [event("Fotball", ["s"], 18)], [])[0]  # det samme for et annet barn er noe annet
    b.tick(DAY, first["trip"]["bring"][0]["id"], True)
    assert [x["done"] for x in trips.add(b, [now], [])[0]["trip"]["bring"]] == [True, False]


def test_usual_driver_can_be_opened_for_one_day():
    b, e, later = family(), event("Fotball", ["a"], 18), event("Fotball", ["a"], 18, day=DAY + timedelta(days=7))
    trips.set_driver(b, {**e, "who": "m", "always": True})
    assert [x["trip"]["who"] for x in trips.add(b, [e, later], [])] == ["m", "m"]
    trips.set_driver(b, {**e, "who": None})
    out = trips.add(b, [e, later], [])
    assert [x["trip"]["who"] for x in out] == [None, "m"]
    trips.save(b, {**e, "walk": 10, "bring": []})  # tiden endres, og den faste sjåføren står
    assert trips.add(b, [later], [])[0]["trip"]["who"] == "m"
    b.delete_person("m")
    assert b.drivers == {trips.occasion(e): {"who": None}} and not b.trips[trips.activity(e)]["usual"]


def test_only_trips_that_need_a_driver_are_asked_about():
    b = family()
    fotball, tur, skole, hjemme = event("Fotball", ["a"], 18, place="Banen"), event("Tur", ["a", "p"], 10, place="Skogen"), event("Skole", ["a"], 8, place="Skolen", school=True), event("Lekser", ["a"], 15)
    assert all("trip" not in e for e in trips.add(b, [fotball, tur, skole, hjemme], []))
    trips.set_settings(b, {"auto": True, "remind": True, "time": "20:00"})
    out = trips.add(b, [fotball, tur, skole, hjemme], [])
    assert [bool(e.get("trip", {}).get("need")) for e in out] == [True, False, False, False]
    assert [e["title"] for e in trips.open_trips(out, DAY)] == ["Fotball"]
    trips.set_driver(b, {**fotball, "who": "self"})
    assert trips.open_trips(trips.add(b, [fotball], []), DAY) == []
    trips.set_driver(b, {**fotball, "who": "other", "name": "Bestemor"})
    assert trips.add(b, [fotball], [])[0]["trip"]["name"] == "Bestemor"
    trips.save(b, {**fotball, "need": False})
    trips.set_driver(b, {**fotball, "who": None})
    assert not trips.add(b, [fotball], [])[0]["trip"]["need"]


def test_nobody_can_be_in_two_places():
    b = family()
    one, two, three = event("Fotball", ["a"], 18, place="Banen"), event("Svømming", ["s"], 18.25, place="Hallen"), event("Bokklubb", ["m"], 17.75)
    for e in (one, two):
        trips.save(b, {**e, "walk": 20})
        trips.set_driver(b, {**e, "who": "m"})
    a, c, _ = trips.add(b, [one, two, three], [])
    assert a["trip"]["clash"] == ["Svømming", "Bokklubb"] and c["trip"]["clash"] == ["Fotball", "Bokklubb"]
    assert len(trips.open_trips([a, c], DAY)) == 2
    trips.set_driver(b, {**two, "who": "p"})
    assert all("Svømming" not in e["trip"].get("clash", []) for e in trips.add(b, [one, two, three], [])[:2])
    same = event("Håndball", ["s"], 18, place="Banen")
    trips.set_driver(b, {**same, "who": "m"})
    assert "clash" not in trips.add(b, [one, same], [])[0]["trip"]  # samme sted og samme bil


def test_leaving_is_told_once_and_stops_when_they_have_left():
    b, e = family(), event("Fotball", ["a"], 18)
    trips.save(b, {**e, "walk": 30})
    told, before = [], NOW
    while before < NOW + timedelta(hours=2):
        now = before + timedelta(seconds=30)
        told += [(name, now.strftime("%H:%M")) for name, _ in trips.leaving(b, trips.add(b, [e], []), before, now)]
        before = now
    assert told == [("snart", "17:10"), ("fem", "17:25"), ("naa", "17:30")]
    b.tick(DAY, trips.token(trips.occasion(e)), True)
    out = trips.add(b, [e], [])
    assert out[0]["trip"]["gone"] and not trips.leaving(b, out, NOW, NOW + timedelta(hours=2))


def test_school_bag_and_rain():
    b, e = family(), event("Skole", ["a"], 8.5, 5.5, school=True)
    b.save_remember({"person": "a", "text": "Gymtøy", "days": [3]})
    b.save_remember({"person": "s", "text": "Regntøy", "days": [3]})
    trips.save(b, {**e, "walk": 15})
    hours = [{"time": f"2026-09-17T{h:02}:00:00+02:00", "condition": "rainy" if h == 14 else "sunny"} for h in range(24)]
    t = trips.add(b, [e], hours)[0]["trip"]
    assert [x["text"] for x in t["bring"]] == ["Gymtøy"] and t["wet"]
    assert not trips.add(b, [e], hours[:13])[0]["trip"]["wet"]


def test_evening_reminder():
    b = family()
    at = NOW.replace(hour=20)
    assert not trips.remind_due(b, at - timedelta(minutes=1)) and trips.remind_due(b, at) and not trips.remind_due(b, at + timedelta(hours=3))
    b.drive["sent"] = DAY.isoformat()
    assert not trips.remind_due(b, at)
    trips.set_settings(b, {"remind": True, "time": "20:00"})
    assert not trips.remind_due(b, at)  # samme klokkeslett: ikke en gang til
    trips.set_settings(b, {"remind": True, "time": "20:30"})
    assert trips.remind_due(b, at + timedelta(minutes=30))


def test_bad_input_and_storage():
    b, e = family(), event("Fotball", ["a"], 18)
    for body in ({**e, "title": ""}, {**e, "start": "i morgen"}, {**e, "people": None}, {**e, "walk": 999}, {**e, "walk": "x"}):
        with pytest.raises(EngineError):
            trips.save(b, body)
    for body in ({**e, "who": "ukjent"}, {**e, "who": "other", "name": " "}):
        with pytest.raises(EngineError):
            trips.set_driver(b, body)
    trips.set_settings(b, {"auto": 1, "remind": 0, "time": "19:30", "lead": 2, "light": "light.gang", "speaker": "switch.feil"})
    assert (b.drive["lead"], b.drive["light"], b.drive["speaker"], b.drive["time"]) == (5, "light.gang", None, "19:30")
    trips.save(b, {**e, "walk": 0})
    trips.set_driver(b, {**e, "who": "p"})
    again = board.Board(b.dump())
    assert (again.trips, again.drivers, again.drive) == (b.trips, b.drivers, b.drive)
    again.view(NOW + timedelta(days=5))
    assert again.drivers == {} and again.trips
    assert board.Board({}).drive == trips.SETTINGS


def test_name_is_not_said_twice():
    assert trips.headline("Alex: Håndball", "Alex") == "Alex: Håndball"
    assert trips.headline("Håndball", "Alex") == "Alex: Håndball"
    assert trips.headline("Håndball", "") == "Håndball"


def test_everything_about_a_trip_in_one_go():
    b, e, later = family(), event("Fotball", ["a"], 18), event("Fotball", ["a"], 18, day=DAY + timedelta(days=7))
    trips.set_driver(b, {**e, "who": "m"})
    trips.save(b, {**e, "walk": 15, "bring": ["Sko"], "usual": {"who": "p"}})
    assert [x["trip"]["who"] for x in trips.add(b, [e, later], [])] == ["p", "p"] and trips.add(b, [e], [])[0]["trip"]["always"] == {"who": "p"}
    trips.set_driver(b, {**later, "who": "m"})  # bare den ene gangen
    trips.save(b, {**e, "walk": 20, "bring": ["Sko"], "usual": {"who": "p"}})
    assert [x["trip"]["who"] for x in trips.add(b, [e, later], [])] == ["p", "m"]
    with pytest.raises(EngineError):
        trips.save(b, {**e, "walk": 20, "bring": [], "usual": {"who": "other"}})
    assert b.trips
    trips.save(b, {**e, "walk": None, "bring": [], "usual": None, "need": None})
    assert not b.trips and not b.drivers and "trip" not in trips.add(b, [later], [])[0]
