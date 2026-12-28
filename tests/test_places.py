"""Adresseforslag og reisetid."""
import importlib

import pytest
from test_board import EngineError

places = importlib.import_module("fo_board.places")


def entur(name, layer="address", number=None, town="Trondheim", code="7072"):
    return {"geometry": {"coordinates": [10.365868, 63.371585]}, "properties": {"names": {"default": name}, "layer": layer, "address": {"houseNumber": number, "postalCode": code, "locality": town}}}


def test_number_first_or_last():
    assert [places.turned(x) for x in ("36 Storg", "36B Storgata", "Storgata 36", "7. juni-plassen", "36")] == ["Storg 36", "Storgata 36B", "Storgata 36", "7. juni-plassen", "36"]
    q = places.search("entur", "36 Storg", 63.4217, 10.3951)[2]["params"]
    assert q["q"] == "Storg 36" and (q["lat"], q["lon"]) == ("63.4", "10.4")
    assert "place" not in places.search("transitous", "Baker Street", 0, 0)[2]["params"]
    with pytest.raises(EngineError):
        places.search("entur", "St", 1, 1)


def test_suggestions():
    got = places.read_search("entur", {"features": [entur("Storgata 36", number="36"), entur("Storgata 36", number="36"), entur("Storgata", code=None), entur("Holdeplassen", "stopPlace"), entur("Hallen", "poi", code=None), {}]})
    assert [(x["text"], x["street"]) for x in got] == [("Storgata 36, 7072 Trondheim", False), ("Storgata, Trondheim", True), ("Hallen, Trondheim", False)]
    got = places.read_search("transitous", [{"type": "ADDRESS", "name": "22 Baker Street", "lat": 51.5, "lon": -.15, "areas": [{"name": "England"}, {"name": "City of Westminster", "default": True}]}, {"type": "STOP", "name": "x", "lat": 1, "lon": 1}, {"type": "PLACE", "name": "Uten sted"}])
    assert [x["text"] for x in got] == ["22 Baker Street, City of Westminster"]
    assert places.read_search("entur", None) == [] and places.read_search("transitous", None) == []


def test_travel():
    method, url, extra = places.route("bil", (63.371585, 10.365868), {"lat": 63.42, "lon": 10.39})
    assert url.endswith("/routed-car/route/v1/driving/10.366,63.372;10.39,63.42")
    assert places.read_route({"routes": [{"duration": 558.6, "distance": 5439.9}]}) == {"min": 10, "km": 5.4}
    assert [places.leave_before(n) for n in (1, 10, 11, 14, 400)] == [10, 15, 20, 20, 240]
    for bad in (None, {}, {"routes": []}, []):
        with pytest.raises(EngineError):
            places.read_route(bad)


def at(text):
    from datetime import datetime
    return datetime.fromisoformat(f"2026-12-28T{text}:00+01:00")


def test_bus_takes_the_last_one_that_makes_it():
    def leg(mode, start, line=None, name="Origin"):
        return {"mode": mode, "expectedStartTime": at(start).isoformat(), "line": line and {"publicCode": line}, "fromPlace": {"name": name}}

    def pattern(a, b, *legs):
        return {"expectedStartTime": at(a).isoformat(), "expectedEndTime": at(b).isoformat(), "legs": list(legs)}
    data = {"data": {"trip": {"tripPatterns": [pattern("13:10", "13:40", leg("foot", "13:10"), leg("bus", "13:15", "3", "Torget")), pattern("13:25", "13:55", leg("foot", "13:25"), leg("bus", "13:30", "3", "Torget"), leg("tram", "13:45", "1", "Lia")),
                                               pattern("13:40", "14:10", leg("bus", "13:40", "3", "Torget")), pattern("13:30", "13:50", leg("foot", "13:30"))]}}}
    got = places.read_transit("entur", data, at("13:55"))
    assert got["leave"][11:16] == "13:25" and got["arrive"][11:16] == "13:55" and got["min"] == 30
    assert places.words(got["legs"]) == ["Buss 3 kl. 13:30 fra Torget.", "Trikk 1 kl. 13:45 fra Lia."]
    assert places.before_start(got["leave"], at("14:00")) == 35
    assert places.read_transit("entur", data, at("13:20"), arrive=False)["arrive"][11:16] == "13:55"
    for bad in (None, {"data": {"trip": None}}, data):
        with pytest.raises(EngineError):
            places.read_transit("entur", bad, at("09:00"))
    other = {"itineraries": [{"startTime": "2026-12-28T12:21:00Z", "endTime": "2026-12-28T12:45:00Z", "legs": [{"mode": "WALK", "startTime": "2026-12-28T12:21:00Z", "from": {"name": "START"}}, {"mode": "SUBWAY", "displayName": "M3", "startTime": "2026-12-28T12:26:00Z", "from": {"name": "Torvet"}}]}]}
    assert places.words(places.read_transit("transitous", other, at("13:55"))["legs"]) == ["Bane M3 kl. 13:26 fra Torvet."]


def test_directions_open_the_right_map():
    spot = {"lat": 63.42, "lon": 10.39}
    go = lambda *a, mode="bil": places.directions(*a, "Storgata 12, Fjellhaug", spot, mode)  # noqa: E731
    assert go("egen", "ios", "19.1")["uri"] == "https://maps.apple.com/directions?destination=63.42%2C10.39&mode=driving"
    assert go("egen", "ios", "17.6", mode="buss")["uri"] == "https://maps.apple.com/?daddr=63.42%2C10.39&dirflg=r"
    android = go("egen", "android", "16")
    assert android["action"] == "URI" and android["uri"] == "deep-link://geo:0,0?q=63.42%2C10.39%28Storgata%2012%2C%20Fjellhaug%29"
    assert go("google", "ios", "19", mode="gange")["uri"] == "https://www.google.com/maps/dir/?api=1&destination=63.42%2C10.39&travelmode=walking"
    assert go("waze", "ios", "19")["uri"] == "https://waze.com/ul?ll=63.42%2C10.39&navigate=yes"
    assert "destination=Storgata%201&" in places.directions("egen", "", None, "Storgata 1", None, "bil")["uri"]


def test_by_home_and_distance():
    assert places.route("bil", (63.1, 10.1), {"lat": 63.42, "lon": 10.39}, (63.2, 10.2))[1].endswith("/10.100,63.100;10.200,63.200;10.39,63.42")
    assert places.meters((63.42, 10.39), (63.42, 10.39)) == 0 and 1100 < places.meters((63.42, 10.39), (63.43, 10.39)) < 1125


def test_who_is_located_and_when():
    board = importlib.import_module("fo_board.board")
    trips = importlib.import_module("fo_board.trips")
    b = board.Board()
    mum, dad, alex = (b.save_person({"name": n})["id"] for n in ("Mamma", "Pappa", "Alex"))
    trips.set_settings(b, {"locate": 60, "locate_who": [mum, dad, "x"], "maps": "tull", "mode": "buss"})
    assert b.drive["locate_who"] == [mum, dad] and b.drive["maps"] == "egen" and b.drive["mode"] == "buss"
    e = {"title": "Tannlege", "people": [mum], "start": at("14:00").isoformat(), "end": at("15:00").isoformat(), "place": "Storgata 12"}
    due = lambda x, a, c: [i for _, i in trips.to_locate(b, [x], at(a), at(c))]  # noqa: E731
    assert due(e, "12:59", "13:00") == [mum] and due(e, "13:00", "13:01") == [] and due(e, "12:00", "12:30") == []
    assert due({**e, "people": [alex], "trip": {"who": dad}}, "12:59", "13:00") == [dad]
    for skip in ({"place": ""}, {"all_day": True}, {"private": True}, {"school": True}, {"trip": {"gone": True}}):
        assert due({**e, **skip}, "12:59", "13:00") == []
    trips.forget_person(b, mum)
    assert b.drive["locate_who"] == [dad]
    trips.set_settings(b, {"locate": 17})
    assert b.drive["locate"] is None and due(e, "12:59", "13:00") == []


def test_only_the_place_that_was_written():
    hit = lambda name, where="7072 Trondheim": {"name": name, "text": f"{name}, {where}"}  # noqa: E731
    for text, name in (("Trondheim torg", "Trondheim Torg"), ("Storgata 36, 7072 Trondheim, Norge", "Storgata 36"), ("Hallen", "Hallen"), ("Storgata 36", "Storgata 36")):
        assert places.fits(text, hit(name)), text
    for text, name in (("Hos Ella", "Ellas kafé"), ("Rom 204", "Romveien 204"), ("", "Hallen"), ("Møterom 3", "Møllevegen 3")):
        assert not places.fits(text, hit(name)), text


def test_travel_is_chosen_with_the_event():
    board = importlib.import_module("fo_board.board")
    trips = importlib.import_module("fo_board.trips")
    b = board.Board()
    mum = b.save_person({"name": "Mamma"})["id"]
    e = {"title": "Tannlege", "people": [mum], "start": at("14:00").isoformat(), "end": at("15:00").isoformat(), "place": "Storgata 12"}
    trips.set_way(b, e, 40, "buss")
    got = trips.add(b, [e], [])[0]["trip"]
    assert got["mode"] == "buss" and got["leave"][11:16] == "13:20"
    trips.save(b, {**e, "walk": 40, "bring": ["Kort"], "usual": {"who": mum}})
    assert b.trips[trips.activity(e)]["mode"] == "buss"  # står når noe annet endres
    new = {**e, "title": "Tannlegen"}
    trips.set_way(b, new, None, "bil", {"title": "Tannlege", "people": [mum], "repeats": False})
    assert list(b.trips) == [trips.activity(new)]
    assert b.trips[trips.activity(new)] == {"walk": None, "bring": ["Kort"], "need": None, "usual": {"who": mum}, "mode": "bil"}
    trips.save(b, {**new, "walk": None, "bring": [], "usual": None, "need": None, "mode": None})
    assert not b.trips
