"""Feilrapporten skal aldri ha med noe privat."""
import importlib
import json

import test_board

report = importlib.import_module("fo_board.report")
board = importlib.import_module("fo_board.board")
trips = importlib.import_module("fo_board.trips")
SECRET = "Hemmelig"


def full():
    b = board.Board()
    ids = [b.save_person({"name": f"{SECRET} {n}", "tracker": f"person.{SECRET.lower()}", "phone": f"mobile_app_{SECRET.lower()}", "calendars": [f"calendar.{SECRET.lower()}"]})["id"] for n in "ab"]
    b.people[0]["stay"] = {"plan": {"kind": "uker", "even": True, "day": 0, "at": "skole", "note": SECRET}, "swaps": []}
    b.save_dish(SECRET, [SECRET])
    b.set_dinner("2026-12-28", SECRET, SECRET)
    b.messages.append({"text": SECRET})
    b.places[SECRET] = {"name": SECRET, "lat": 63.123456, "lon": 10.654321}
    b.waste.update(address={"id": SECRET, "name": SECRET})
    b.mail.update(code="7072")
    b.stops.append({"source": "entur", "stop": SECRET, "name": SECRET, "routes": [SECRET], "walk": 3})
    b.house.append({"id": "1", "kind": "oppvask", "name": SECRET, "entity": f"sensor.{SECRET}", "ask": True, "tasks": {"1": SECRET}})
    b.feed.update(on=True, token=SECRET)
    b.drive.update(light=f"light.{SECRET}", speaker=f"media_player.{SECRET}", locate=30, locate_who=ids)
    trips.save(b, {"title": SECRET, "people": ids[:1], "start": "2026-12-28T14:00:00+01:00", "walk": 10, "bring": [SECRET]})
    return b


def test_nothing_private():
    b = full()
    text = json.dumps(report.board(b)).casefold()
    assert SECRET.casefold() not in text and "7072" not in text and "63.1" not in text and not any(p["id"] in text for p in b.people)
    got = report.board(b)
    assert got["count"]["dishes"] == 1 and got["people"]["with_phone"] == 2 and got["leaving"]["located"] == 2 and got["leaving"]["light"] is True
    assert got["two_homes"] == [{"kind": "uker", "even": True, "day": 0, "at": "skole"}] and got["mail"]["looked_up"]
    assert json.loads(json.dumps(got)) == got
    assert report.board(board.Board())["people"]["adults"] == 0  # et tomt oppsett går også


def test_problems_without_names():
    assert report.problems([f"calendar.{SECRET}", "calendar.x", "entur NSR:StopPlace:1", "avfall", SECRET]) == {"calendar": 2, "entur": 1, "avfall": 1, "annet": 1}


def test_every_store_is_known():
    """Kommer det noe nytt på tavla, må det vurderes her også."""
    seen = {*report.COUNTED, "dinner_at", "dinner_days", "count", "people", "done", "shop_for", "shop_from", "shop_sections", "bought", "theme", "pages", "looks", "stops", "waste", "mail", "remind", "show", "feed", "guide", "drive", "marks", "cook", "adult", "adult_tasks", "tablets", "house", "control", "central", "mealie"}
    assert set(test_board.board.Board().dump()) == seen
