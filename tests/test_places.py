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
