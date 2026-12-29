"""Hjemmesentral: hva tavla tar med av seg selv, og hva de voksne velger."""
from datetime import datetime, timedelta, timezone

import pytest

from test_rooms import AREAS, THINGS, EngineError, area, importlib, rooms, thing

central = importlib.import_module("fo.central")
LIMITS = {**rooms.SETTINGS, "on": True}
ON = {**central.SETTINGS, "on": True, "mode": "auto"}


def got(things=THINGS, areas=AREAS, live=True):
    return {x["id"]: x for x in central.judge(areas, things, live)}


def test_only_what_belongs():
    g = got()
    assert {i for i, x in g.items() if not x["take"]} == {"light.alle", "switch.vifte", "switch.teknisk", "media_player.tv"}
    assert all(x["why"] for x in g.values() if not x["take"])
    assert not got(live=False)["light.dod"]["take"]  # uten kontakt ved oppsettet, men blir ikke borte senere
    assert not got(live=False)["media_player.kopi"]["take"]


def test_one_measure_of_each():
    def t(ident, name, value, kind="temperature", device=None, room="kjokken"):
        return {**thing(ident, room, name, value, device_class=kind), "device": device}
    a = [area("kjokken", "Kjøkken"), area("stue", "Stue", temperature="21")]
    g = got([t("sensor.kjoleskap", "Kjøleskap temperatur", "4"), t("sensor.a", "A", "30", device="d1"), t("sensor.b", "Luft", "22", device="d2"), t("sensor.f", "Fukt", "40", "humidity", "d2"), t("sensor.co2", "CO2", "700", "carbon_dioxide"),
             t("sensor.dod", "Ute av drift", "unavailable"), t("sensor.stue", "Stue", "20", room="stue"), thing("sensor.volt", "stue", "Spenning", "230", device_class="voltage")], a)
    assert {i for i, x in g.items() if x["take"]} == {"sensor.b", "sensor.f", "sensor.co2"}  # sensoren som også måler fukt, er den for lufta. Området i Home Assistant går foran
    assert "sensor.volt" not in g


def test_signal_lights():
    g = got([thing("light.led", "stue", "Ruter status LED", "on"), thing("light.a", "stue", "Leselampe", "on"), thing("light.b", "stue", "Lys status", "on")])
    assert [i for i, x in g.items() if x["take"]] == ["light.a", "light.b"]


def view(**new):
    return central.view(AREAS, THINGS, {**ON, **new}, LIMITS)


def ids(v):
    return {x["id"] for r in v["rooms"] for k in ("lights", "heat", "media", "doors") for x in r[k]}


def test_auto_and_own():
    v = view()
    assert "light.tak" in ids(v) and "light.alle" not in ids(v) and "switch.vifte" not in ids(v)
    assert next(r for r in v["rooms"] if r["id"] == "bad")["motion"] is True
    v = view(hidden=["light.tak"], shown=["switch.vifte", "media_player.tv"], rooms_off=["bad"], order=["gang", "stue"])
    assert "light.tak" not in ids(v) and {"switch.vifte", "media_player.tv"} <= ids(v)
    assert [r["id"] for r in v["rooms"]][:2] == ["gang", "stue"] and "bad" not in [r["id"] for r in v["rooms"]]
    v = view(mode="egen", shown=["light.hylle", "light.alle"])
    assert ids(v) == {"light.hylle", "light.alle"} and [(r["id"], r["temp"]) for r in v["rooms"]] == [("stue", 21.5)]
    assert view(mode="egen")["rooms"] == []


def test_colors_and_alarms():
    things = [thing("light.f", "stue", "Farge", "on", brightness=128, supported_color_modes=["color_temp", "xy"], min_color_temp_kelvin=2000, max_color_temp_kelvin=6500, color_temp_kelvin=2700, rgb_color=(255, 160, 60)),
              thing("light.d", "stue", "Dim", "on", supported_color_modes=["brightness"]), thing("binary_sensor.r", "stue", "Røykvarsler", "off", device_class="smoke")]
    v = central.view(AREAS, things, ON, LIMITS)
    r = v["rooms"][0]
    f = next(x for x in r["lights"] if x["id"] == "light.f")
    assert (f["ct"], f["color"], r["alarms"][0]["kind"], r["alarms"][0]["on"]) == ([2000, 6500, 2700], "#ffa03c", "royk", False)
    assert "ct" not in next(x for x in rooms.build(AREAS, things, LIMITS)["rooms"][0]["lights"] if x["id"] == "light.f")
    assert central.plan(v, {"do": "varme", "id": "light.f", "value": 9000}) == [("light", "turn_on", {"color_temp_kelvin": 6500}, ["light.f"])]
    assert central.plan(v, {"do": "farge", "id": "light.f", "value": "#ff0010"}) == [("light", "turn_on", {"rgb_color": [255, 0, 16]}, ["light.f"])]
    for bad in ({"do": "farge", "id": "light.f", "value": "rød"}, {"do": "varme", "id": "light.d", "value": 3000}, {"do": "pa", "id": "light.ukjent"}):
        with pytest.raises(EngineError):
            central.plan(v, bad)


def test_control():
    v = view()
    with pytest.raises(EngineError) as err:
        central.plan(v, {"do": "apne", "id": "lock.dor"})
    assert err.value.code == "pin_kreves" and central.plan(v, {"do": "apne", "id": "lock.dor"}, True)[0][1] == "unlock"
    night = central.plan(v, {"do": "god_natt"})
    assert night[-1] == ("media_player", "media_pause", {}, ["media_player.sonos"]) and all(s in ("turn_off", "media_pause") for _, s, _, _ in night)


def test_settings():
    old = {**central.SETTINGS}
    with pytest.raises(EngineError):
        central.settings(old, {"on": True}, ["stue"], set())  # må settes opp først
    new = central.settings(old, {"on": True, "mode": "auto", "hidden": ["light.a", "tull", "light.b"], "shown": ["light.b"], "rooms_off": ["stue", "x"], "order": ["ute", "x"], "pages_off": ["vaer", "x"], "power": "sensor.w"}, ["stue"], {"light.a", "light.b", "sensor.w"})
    assert (new["hidden"], new["shown"], new["rooms_off"], new["order"], new["pages_off"], new["power"], new["energy"], new["pin"]) == (["light.a"], ["light.b"], ["stue"], ["ute"], ["vaer"], "sensor.w", None, False)
    assert central.settings(new, {"hidden": ["light.a"]}, ["stue"], set())["hidden"] == ["light.a"]  # borte en stund, men ikke glemt
    for bad in ({"mode": "x"}, {"chooser": "x"}, {"corner": "x"}):
        with pytest.raises(EngineError):
            central.settings(new, bad, [], set())


def test_events_batteries_and_power():
    now = datetime(2026, 9, 17, 19, 10, tzinfo=timezone.utc)
    def x(e, ago, device=None):
        return {**e, "changed": now - timedelta(minutes=ago), "device": device}
    things = [x(thing("lock.dor", "gang", "Ytterdør", "locked"), 5), x(thing("binary_sensor.v", "gang", "Gang vindu", "on", device_class="window"), 3), x(thing("lock.x", "gang", "Rett etter omstart", "locked"), 299), x(thing("cover.g", "gang", "Gardin", "open", device_class="blind"), 1), x(thing("lock.d", "gang", "Død", "unavailable"), 1)]
    e = central.events(things, {"gang": "Gang"}, now, now - timedelta(minutes=300))
    assert [(i["name"], i["state"]) for i in e] == [("Vindu", "apen"), ("Ytterdør", "last")]
    b = [x(thing("sensor.b", "gang", "Dørsensor batteri", "9", device_class="battery"), 0, "d"), x(thing("sensor.c", "gang", "Ny batteri", "90", device_class="battery"), 0), x(thing("binary_sensor.d", "gang", "Knapp Battery", "on", device_class="battery"), 0)]
    assert central.low_batteries(b) == [{"name": "Knapp", "pct": None}, {"name": "Dørsensor", "pct": 9}]
    q = central.bars([(now - timedelta(minutes=1), 100), (now - timedelta(minutes=9), 300), (now - timedelta(hours=11, minutes=50), 50), (now - timedelta(hours=13), 9)], now)
    assert (len(q), q[47], q[0], q[20]) == (48, 200, 50, None)
