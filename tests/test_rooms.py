"""Styring: rommene fra Home Assistant, og hva tavla får lov til å gjøre."""
import importlib
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1] / "custom_components/familie_oppdrag"
if "fo" not in sys.modules:
    package = types.ModuleType("fo")
    package.__path__ = [str(ROOT)]
    sys.modules["fo"] = package
rooms = importlib.import_module("fo.rooms")
EngineError = importlib.import_module("fo.engine").EngineError


def area(ident, name, floor=None, level=None, **more):
    return {"id": ident, "name": name, "floor": floor, "level": level, **more}


def thing(ident, room, name, state, **attributes):
    return {"id": ident, "domain": ident.split(".")[0], "area": room, "name": name, "state": state, "attributes": attributes}


AREAS = [area("stue", "Stue", "Første etasje", 1, temperature="21.5"), area("gang", "Gang", "Første etasje", 1), area("trapp", "Trapp", "Andre etasje", 2), area("bad", "Bad", "Andre etasje", 2),
         area("hage", "Hage", "Ute"), area("bod", "Utebod"), area("server", "Server"), area("tom", "Tomt rom")]
DIM = {"supported_color_modes": ["brightness"]}
THINGS = [thing("light.tak", "stue", "Stue taklys", "on", brightness=204, **DIM), thing("light.hylle", "stue", "Hylle", "on", supported_color_modes=["onoff"]),
          thing("light.dod", "stue", "Død lampe", "unavailable", **DIM), thing("light.alle", "stue", "Alle i stua", "on", entity_id=["light.tak", "light.hylle"], **DIM),
          thing("switch.vifte", "stue", "Vifte", "off"), thing("switch.teknisk", "server", "Server strøm", "on"),
          thing("climate.pumpe", "stue", "Varmepumpe", "heat", temperature=22, current_temperature=21, min_temp=10, max_temp=30, hvac_action="heating"),
          thing("media_player.sonos", "stue", "Høyttaler", "playing", media_title="Kveld", volume_level=.2, supported_features=1 | 4 | 16 | 32), thing("media_player.kopi", "stue", "Høyttaler", "idle", supported_features=1),
          thing("media_player.tv", "stue", "TV", "on", device_class="tv"), thing("lock.dor", "gang", "Ytterdør", "locked"), thing("cover.port", "bod", "Port", "closed", device_class="garage"),
          thing("cover.gardin", "bad", "Gardin", "open", device_class="blind"), thing("binary_sensor.vindu", "bad", "Vindu", "on", device_class="window"), thing("binary_sensor.bev", "bad", "Bevegelse", "on", device_class="motion"),
          thing("light.hage", "hage", "Hagelys", "on", supported_color_modes=["onoff"]), thing("light.trapp", "trapp", "Trappelys", "off", **DIM)]


def view(**new):
    return rooms.build(AREAS, THINGS, {**rooms.SETTINGS, "on": True, **new})


def room(v, ident):
    return next(r for r in v["rooms"] if r["id"] == ident)


def test_rooms_from_areas():
    v = view()
    assert [r["id"] for r in v["rooms"]] == ["trapp", "bad", "stue", "gang", "ute"]  # øverste etasje først, ute til slutt. Tomme rom og rom med bare tekniske brytere vises ikke
    stue = room(v, "stue")
    assert [x["name"] for x in stue["lights"]] == ["Død lampe", "Hylle", "Taklys"] and stue["temp"] == 21.5
    assert (stue["on"], stue["pct"], v["on"]) == (2, 90, 3)  # lampa uten kontakt og gruppa teller ikke
    assert [(x["id"], x["state"]) for x in stue["media"]] == [("media_player.sonos", "spiller")]
    assert room(v, "ute")["name"] == "Ute" and [x["kind"] for x in room(v, "ute")["doors"]] == ["port"]
    assert [(x["kind"], x["state"]) for x in room(v, "bad")["doors"]] == [("gardin", "apen"), ("vindu", "apen")]
    assert v["floors"]


def test_choices():
    v = view(hidden=["bad"], join={"trapp": "gang"}, switches=["switch.vifte"])
    assert [r["id"] for r in v["rooms"]] == ["stue", "gang", "ute"]
    assert [x["name"] for x in room(v, "gang")["lights"]] == ["Trappelys"]
    assert "switch.vifte" in [x["id"] for x in room(v, "stue")["lights"]]
    assert not view(hidden=["gang", "bad"], join={"trapp": "gang"})["floors"]
    new = rooms.settings(rooms.SETTINGS, {"on": 1, "hidden": ["bad", "ukjent"], "join": {"trapp": "gang", "gang": "stue", "x": "y"}, "switches": ["switch.borte"]}, [a["id"] for a in AREAS], ["switch.vifte"])
    assert new["on"] is True and new["hidden"] == ["bad"] and new["join"] == {"gang": "stue"} and new["switches"] == []
    for bad in ({"min": 30, "max": 20}, {"back": 3}, {"max": "varmt"}, {"max": 60}):
        with pytest.raises(EngineError):
            rooms.settings(rooms.SETTINGS, bad, [], [])


def test_actions():
    v = view()
    assert rooms.plan(v, {"do": "nivaa", "id": "light.tak", "value": 40}) == [("light", "turn_on", {"brightness_pct": 40}, ["light.tak"])]
    assert rooms.plan(v, {"do": "nivaa", "id": "light.tak", "value": 0})[0][1] == "turn_off"
    assert rooms.plan(v, {"do": "alt_av"}) == [("light", "turn_off", {}, ["light.hylle", "light.tak", "light.hage"])]
    assert rooms.plan(v, {"do": "rom_nivaa", "id": "stue", "value": 30}) == [("light", "turn_on", {"brightness_pct": 30}, ["light.tak"])]
    assert rooms.plan(v, {"do": "rom_pa", "id": "trapp"}) == [("light", "turn_on", {}, ["light.trapp"])]
    assert rooms.plan(v, {"do": "grader", "id": "climate.pumpe", "value": 99})[0][2] == {"temperature": 28}  # aldri over grensa
    assert rooms.plan(v, {"do": "volum", "id": "media_player.sonos", "value": 30})[0][2] == {"volume_level": .3}
    assert rooms.plan(v, {"do": "las", "id": "lock.dor"})[0][1] == "lock"
    assert rooms.plan(v, {"do": "apne", "id": "cover.gardin"})[0][1] == "open_cover"


@pytest.mark.parametrize("ident", ["lock.dor", "cover.port"])
def test_opening_needs_the_pin(ident):
    with pytest.raises(EngineError) as err:
        rooms.plan(view(), {"do": "apne", "id": ident})
    assert err.value.code == "pin_kreves"
    assert rooms.plan(view(), {"do": "apne", "id": ident}, adult=True)[0][1] in ("unlock", "open_cover")


@pytest.mark.parametrize("body", [
    {"do": "av", "id": "switch.teknisk"}, {"do": "av", "id": "switch.vifte"}, {"do": "av", "id": "light.finnes_ikke"}, {"do": "pa", "id": "light.dod"}, {"do": "nivaa", "id": "light.hylle", "value": 4},
    {"do": "nivaa", "id": "light.tak", "value": "mye"}, {"do": "nivaa", "id": "light.tak", "value": 300}, {"do": "turn_on", "id": "lock.dor"}, {"do": "neste", "id": "media_player.kopi"}, {}, {"do": "apne", "id": "binary_sensor.vindu"}])
def test_only_what_is_shown(body):
    with pytest.raises(EngineError):
        rooms.plan(view(), body)


def test_hidden_room_cannot_be_controlled():
    with pytest.raises(EngineError):
        rooms.plan(view(hidden=["gang"]), {"do": "apne", "id": "lock.dor"}, adult=True)
    assert rooms.plan(view(hidden=["hage", "stue"]), {"do": "alt_av"}) == []


def test_names():
    assert rooms.short("Stue taklys", "Stue") == "Taklys"
    assert rooms.short("Taklys (stue)", "Stue") == "Taklys"
    assert rooms.short("Stue", "Stue") == "Stue"
    assert rooms.short("Stuelampe", "Stue") == "Stuelampe"


def test_unknown_can_still_be_controlled():
    """Lys og låser som ikke sier fra om tilstanden, står som ukjent til de brukes første gang."""
    v = rooms.build(AREAS, [thing("light.ny", "stue", "Ny", "unknown", **DIM), thing("lock.ny", "gang", "Ny", "unknown")], {**rooms.SETTINGS, "on": True})
    assert room(v, "stue")["lights"][0]["ok"] and not room(v, "stue")["lights"][0]["on"]
    assert rooms.plan(v, {"do": "nivaa", "id": "light.ny", "value": 40})[0][2] == {"brightness_pct": 40}
    assert rooms.plan(v, {"do": "las", "id": "lock.ny"})[0][1] == "lock"
    with pytest.raises(EngineError):
        rooms.plan(v, {"do": "apne", "id": "lock.ny"})
