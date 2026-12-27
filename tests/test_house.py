"""Prøver huset som følger med: når en maskin er ferdig, når dunkene skal ut, og hvem som får oppdraget."""
import importlib
import sys
import types
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
pkg = types.ModuleType("fo_house")
pkg.__path__ = [str(ROOT)]
sys.modules["fo_house"] = pkg
house = importlib.import_module("fo_house.house")
engine = importlib.import_module("fo_house.engine")
T0 = datetime(2026, 12, 1, 17, 0, tzinfo=ZoneInfo("Europe/Oslo"))


def rule(kind="oppvask", entity="sensor.x", **more):
    return house.save([], {"kind": kind, "entity": entity, "name": "X", **more})


def play(r, steps, unit="W"):
    """steps: (minutt, tilstand). Lesingene gjentas hvert halve minutt, slik det gjøres hjemme. Gir minuttene det ble klart."""
    out, now, state, plan = [], 0.0, None, dict(steps)
    while now <= max(plan):
        state = plan.get(now, state)
        before = r.get("ready")
        house.step(r, house.read(r, state, unit), T0 + timedelta(minutes=now), unit in ("W", "kW"))
        if r.get("ready") and not before:
            out.append(now)
        now += .5
    return out


def test_dishwasher_on_a_smart_plug():
    assert play(rule(), [(0, "0.4"), (5, "1900"), (20, "60"), (40, "2"), (55, "1800"), (70, "3"), (120, "3")]) == [90]  # pausen på et kvarter er ikke slutten
    assert play(rule(), [(0, "0"), (5, "1900"), (8, "0"), (60, "0")]) == []  # noen trykket feil
    assert play(rule(), [(0, "0"), (5, "0.08"), (60, "0"), (90, "0")], "kW") == [80]


def test_nothing_happens_when_the_sensor_is_away():
    r = rule()
    assert play(r, [(0, "0"), (5, "900"), (30, "unavailable"), (60, "900"), (80, "0"), (101, "0")]) == [100]


def test_machines_that_say_it_themselves():
    assert play(rule(), [(0, "BSH.Common.EnumType.OperationState.Ready"), (5, "BSH.Common.EnumType.OperationState.Run"), (90, "BSH.Common.EnumType.OperationState.Finished"), (99, "BSH.Common.EnumType.OperationState.Ready")], None) == [90]
    assert play(rule("vask"), [(0, "off"), (5, "on"), (60, "off"), (70, "off")], None) == [60]
    assert play(rule("vask"), [(0, "end"), (5, "end")], None) == []  # sto slik fra før
    assert play(rule("tork"), [(0, "idle"), (5, "Drying"), (30, "noe helt annet"), (50, "Program ended"), (60, "off")], None) == [50]


def test_starting_again_means_somebody_emptied_it():
    r = rule("vask")
    play(r, [(0, "off"), (5, "on"), (60, "off")], None)
    assert r["ready"]
    house.step(r, "run", T0 + timedelta(minutes=70))
    assert r["ready"]
    house.step(r, "run", T0 + timedelta(minutes=74))
    assert not r["ready"]


def test_other_things_come_and_go():
    r = rule("annet", "binary_sensor.kattedo")
    assert play(r, [(0, "on"), (5, "on")], None) == []  # var på da regelen ble laget
    assert play(r, [(0, "off"), (5, "on"), (6, "on")], None) == [5]
    house.step(r, "idle", T0)
    assert r["ready"] is None


def test_bins():
    r = rule("avfall", None)
    at = lambda day, hour: T0.replace(day=day, hour=hour)  # noqa: E731
    assert not house.bins(r, ["2026-12-02"], at(1, 15)) and house.bins(r, ["2026-12-02"], at(1, 16)) and r["ready"]
    r["ready"] = None  # noen har gjort det
    assert not house.bins(r, ["2026-12-02"], at(1, 20)) and not house.bins(r, ["2026-12-02"], at(2, 7)) and not r["ready"]
    assert house.bins(r, ["2026-12-09"], at(8, 18)) and house.bins(r, ["2026-12-09"], at(9, 12)) and not r["ready"]


@pytest.mark.parametrize("body", [{"kind": "tull", "entity": "sensor.x"}, {"kind": "vask"}, {"kind": "vask", "entity": "light.x"}, {"kind": "annet", "entity": "binary_sensor.x"}])
def test_rules_that_make_no_sense(body):
    with pytest.raises(engine.EngineError):
        house.save([], body)


def test_suggestions_put_the_machine_first():
    states = [{"id": "sensor.stue_effekt", "name": "Stua", "state": "20", "unit": "W"}, {"id": "sensor.dishwasher_state", "name": "Dishwasher state", "state": "idle", "unit": None}, {"id": "sensor.oppvask_effekt", "name": "Oppvask effekt", "state": "2", "unit": "W"},
              {"id": "sensor.dishwasher_time", "name": "Dishwasher time", "state": "45", "unit": "min"}, {"id": "switch.lampe", "name": "Lampe", "state": "off", "unit": None}, {"id": "binary_sensor.dor", "name": "Dør", "state": "off", "unit": None}]
    assert [s["id"] for s in house.suggest("oppvask", states)] == ["sensor.dishwasher_state", "sensor.oppvask_effekt", "sensor.stue_effekt"]
    assert [s["id"] for s in house.suggest("annet", states)] == ["binary_sensor.dor"]


def test_chore_appears_when_the_house_says_so():
    e = engine.Engine(tasks={})
    e.upsert_task(T0, {"id": "a", "name": "Tømme", "minutes": 10, "kr": 5, "max_per_day": 3, "when": "r1", "photo": True}, "pappa")
    assert e.task_list(T0) == []
    with pytest.raises(engine.EngineError):
        e.submit_task(T0, "s0", "a")
    e.ready = {"r1"}
    assert [(t["available"], t["now"]) for t in e.task_list(T0)] == [(True, True)]
    assert e.submit_task(T0, "s1", "a", photo=True)["photo"] is True
    e.ready = set()
    assert e.task_list(T0)[0]["pending"]
    e.approve_task(T0, "s1", "pappa")
    assert [(t["available"], t["done_today"]) for t in e.task_list(T0)] == [(False, 1)]
    e.ready = {"r1"}
    assert e.task_list(T0)[0]["available"]
    e.upsert_task(T0, {"id": "a", "name": "Tømme"}, "pappa")  # foreldresiden kjenner ikke til feltene, og skal ikke fjerne dem
    assert e.tasks["a"]["when"] == "r1" and e.tasks["a"]["photo"]
    e.upsert_task(T0, {"id": "a", "name": "Tømme", "when": None, "photo": False}, "pappa")
    assert "when" not in e.tasks["a"] and "photo" not in e.tasks["a"]


def test_without_a_sensor_the_family_says_so():
    rules = []
    r = house.save(rules, {"kind": "oppvask", "entity": "", "manual": True, "name": "Oppvaskmaskinen"})
    assert r["entity"] is None and len(rules) == 1
    house.save(rules, {"kind": "avfall"})
    house.save(rules, {"kind": "annet", "manual": True, "entity": "", "name": "Kattedoen"})
    assert len(rules) == 3
    assert house.save(rules, {"id": r["id"], "kind": "oppvask", "entity": "sensor.x", "name": "Oppvaskmaskinen"})["entity"] == "sensor.x"
    with pytest.raises(engine.EngineError):
        house.save(rules, {"kind": "vask", "entity": "", "name": "Vaskemaskinen"})


def test_put_out_by_hand_stays_until_the_sensor_goes_off():
    from datetime import datetime, timezone
    now = datetime(2026, 12, 28, 12, tzinfo=timezone.utc)
    rule = {**dict.fromkeys(house.STATE), "id": "a", "kind": "annet", "last": "idle", "ready": now.isoformat()}
    house.step(rule, "idle", now)
    assert rule["ready"]
    house.step(rule, "run", now)
    house.step(rule, "idle", now)
    assert rule["ready"] is None
