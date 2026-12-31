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


def family():
    t = lambda i, n, **k: {"id": i, "name": n, "minutes": 20, "kr": 5, "max_per_day": 1, "active": True, **k}  # noqa: E731
    return {"a": {"tom": t("tom", "Tømme oppvaskmaskinen"), "sop": t("sop", "Gå ut med søpla")}, "s": {"sop": t("sop", "Gå ut med søpla")}}


def carry_out(rule, name, chosen, tasks):
    """Det hub.py gjør, uten Home Assistant."""
    made = rule.setdefault("made", {})
    for what, kid, t in house.plan(rule, name, chosen, tasks, {"name": name, "minutes": 10, "kr": 5, "max_per_day": 3}):
        if what == "delete":
            del tasks[kid][t["id"]]
        else:
            if "id" not in t:
                t["id"] = t["name"].lower()
                made.setdefault(kid, []).append(t["id"])
            tasks[kid][t["id"]] = t


def test_a_chore_that_was_there_keeps_its_reward_and_comes_back():
    tasks, r = family(), {"id": "r1"}
    carry_out(r, "tømme oppvaskmaskinen", ["a", "s"], tasks)
    assert tasks["a"]["tom"]["minutes"] == 20 and tasks["a"]["tom"]["when"] == "r1" and tasks["a"]["tom"]["name"] == "Tømme oppvaskmaskinen"
    assert r["made"] == {"s": ["tømme oppvaskmaskinen"]}
    carry_out(r, "", [], tasks)  # regelen slettes
    assert tasks["a"]["tom"]["when"] is None and list(tasks["s"]) == ["sop"]  # det regelen laget, blir ikke liggende


def test_new_name_changes_the_same_chore():
    tasks, r = family(), {"id": "r1"}
    carry_out(r, "Tømme oppvaskmaskinen", ["a", "s"], tasks)
    carry_out(r, "Tømme maskinen", ["a", "s"], tasks)
    assert len(tasks["a"]) == 2 and len(tasks["s"]) == 2
    assert tasks["a"]["tom"]["name"] == "Tømme maskinen" and tasks["a"]["tom"]["minutes"] == 20
    carry_out(r, "Tømme maskinen", ["a"], tasks)  # Sam skal ikke ha det lenger
    assert list(tasks["s"]) == ["sop"]


def test_two_rules_cannot_share_a_chore_or_a_name():
    tasks, rules = family(), []
    one = house.save(rules, {"kind": "oppvask", "entity": "sensor.x", "name": "Oppvaskmaskinen"})
    carry_out(one, "Tømme oppvaskmaskinen", ["a", "s"], tasks)
    house.check(rules, one["id"], "Tømme oppvaskmaskinen", ["a", "s"], tasks)  # seg selv går bra
    with pytest.raises(engine.EngineError, match="følger Oppvaskmaskinen"):
        house.check(rules, None, "Tømme oppvaskmaskinen", ["s"], tasks)
    with pytest.raises(engine.EngineError, match="lagt inn fra før"):
        house.save(rules, {"kind": "oppvask", "entity": "sensor.y", "name": "oppvaskmaskinen"})
    assert len(rules) == 1
    tasks["a"]["sop"]["when"] = "borte"  # en regel som ikke finnes lenger, sperrer ikke
    house.check(rules, None, "Gå ut med søpla", ["a"], tasks)


def test_ask_the_parents_first():
    rules = []
    r = house.save(rules, {"kind": "oppvask", "entity": "sensor.x", "name": "Oppvaskmaskinen", "ask": True})
    for t, reading in enumerate(("idle", "run", "end")):
        house.step(r, reading, T0 + timedelta(minutes=t))
    assert r["asked"] and not r["ready"]  # barna ser ingenting ennå
    house.step(r, "idle", T0 + timedelta(minutes=4))
    assert r["asked"]  # maskinen slår seg av, spørsmålet står
    house.step(r, "run", T0 + timedelta(hours=1))
    house.step(r, "run", T0 + timedelta(hours=1, minutes=4))
    assert not r["asked"] and not r["ready"]  # startet på nytt, så noen har tømt den
    r["asked"] = T0.isoformat()
    house.save(rules, {"id": r["id"], "kind": "oppvask", "entity": "sensor.x", "name": "Oppvaskmaskinen"})
    assert r["ask"] and r["asked"]  # uten «ask» i det som sendes, står valget
    house.save(rules, {"id": r["id"], "kind": "oppvask", "entity": "sensor.x", "name": "Oppvaskmaskinen", "ask": False})
    assert r["ready"] and not r["asked"]
    assert not house.save(rules, {"kind": "annet", "manual": True, "name": "Kattedoen", "ask": True})["ask"]  # uten sensor sier en voksen fra selv
    b = house.save(rules, {"kind": "avfall", "ask": True})
    house.bins(b, ["2026-12-02"], T0)
    assert b["asked"] and not b["ready"]
    house.bins(b, ["2026-12-02"], T0 + timedelta(hours=20))
    assert not b["asked"]


def test_the_machine_on_controls():
    """Styring viser maskinen til noen har tømt den, også når ingen barn har fått oppdraget."""
    r = rule("vask")
    show = lambda: (house.machine(r, 12)["state"], house.machine(r, 12)["left"])
    assert show() == ("stille", None)
    play(r, [(0, "off"), (5, "on"), (30, "on")], None)
    assert show() == ("gaar", 12)
    play(r, [(31, "on"), (60, "off")], None)
    assert show() == ("ferdig", None) and r["full"]
    r["ready"] = None  # «Ikke nå»: barna får det ikke, men tøyet ligger der fortsatt
    assert show() == ("ferdig", None)
    house.settle(r)
    assert show() == ("stille", None)
    asked = rule("tork", ask=True)
    play(asked, [(0, "off"), (5, "on"), (60, "off")], None)
    assert not asked.get("ready") and house.machine(asked)["state"] == "ferdig"


def test_minutes_left():
    s = lambda i, state, unit=None, kind=None: {"id": i, "name": i, "state": state, "unit": unit, "device_class": kind}
    left = lambda *near: house.minutes_left(list(near), T0)
    assert left(s("sensor.washer_finish_time", (T0 + timedelta(minutes=38)).isoformat(), kind="timestamp")) == 38
    assert left(s("sensor.vask_remaining_time", "1.5", "h")) == 90 and left(s("sensor.vask_gjenstaende_tid", "42", "min")) == 42
    assert left(s("sensor.washer_finish_time", (T0 - timedelta(minutes=5)).isoformat(), kind="timestamp")) is None  # fra forrige gang
    assert left(s("sensor.vask_remaining_time", "unavailable", "min"), s("sensor.vask_effekt", "1900", "W"), s("sensor.last_seen", T0.isoformat(), kind="timestamp")) is None
