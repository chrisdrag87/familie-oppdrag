"""Dagene posten kommer: svarene fra Posten, PostNord og Posti, og ukedager familien velger selv."""
import importlib
from datetime import date, datetime

import pytest
from test_board import OSLO, EngineError

mail = importlib.import_module("fo_board.mail")
house = importlib.import_module("fo_board.house")
MON = date(2026, 12, 28)


def no_red(_):
    return None


def test_answers_from_three_countries():
    assert mail.read("NO", {"delivery_dates": ["2026-12-30", "2026-12-28"]}) == ["2026-12-28", "2026-12-30"]
    assert mail.read("SE", {"postalCode": "98138", "city": "Kiruna", "delivery": "28 december, 2026", "upcoming": "4 januari, 2027"}) == ["2026-12-28", "2027-01-04"]
    assert mail.read("FI", [{"postalCode": "00100", "deliveryDates": ["2026-12-28", "2027-01-05"]}]) == ["2026-12-28", "2027-01-05"]
    for country, answer in (("NO", {}), ("NO", {"delivery_dates": None}), ("NO", []), ("SE", {"delivery": "N/A", "upcoming": "N/A"}), ("FI", []), ("FI", [None]), ("FI", {"x": 1}), ("NO", {"delivery_dates": "x"})):
        with pytest.raises(EngineError):
            mail.read(country, answer)


def test_postcodes():
    assert mail.read_code("NO", " 0150 ") == "0150" and mail.read_code("SE", "981 38") == "98138"
    for country, code in (("NO", "98138"), ("SE", "1234"), ("FI", ""), ("NO", None)):
        with pytest.raises(EngineError):
            mail.read_code(country, code)
    assert mail.request("FI", "00100")[2] == {"params": {"q": "00100"}}


def test_days_the_family_chooses():
    plan = mail.read_plan([[4, 0, 2, 0], [1, 3]], MON)
    got = mail.days({"plan": plan}, MON, 14, no_red)
    assert got == ["2026-12-28", "2026-12-30", "2027-01-01", "2027-01-05", "2027-01-07"]
    assert "2027-01-01" not in mail.days({"plan": plan}, MON, 14, lambda d: "Nyttårsdag" if d == date(2027, 1, 1) else None)
    assert mail.turned(plan, date(2027, 1, 6)) == [[1, 3], [0, 2, 4]] and mail.turned(plan, date(2027, 1, 12)) == [[0, 2, 4], [1, 3]]
    assert mail.read_plan([[0, 1], [1, 0]], MON)["weeks"] == [[0, 1]]
    for weeks in ([], [[]], [[], []], [[7]], "x", [["0"]], None):
        with pytest.raises(EngineError):
            mail.read_plan(weeks, MON)


def test_the_chore_comes_in_the_afternoon():
    rules = []
    rule = house.save(rules, {"kind": "post"})
    at = lambda h, d=28: datetime(2026, 12, d, h, 0, tzinfo=OSLO)  # noqa: E731
    days = ["2026-12-28", "2026-12-30"]
    assert not house.post(rule, days, at(9)) and house.post(rule, days, at(15)) and rule["ready"]
    assert not house.post(rule, days, at(16))
    house.settle(rule)
    assert not house.post(rule, days, at(17))  # hentet, og kommer ikke igjen samme dag
    assert house.post(rule, days, at(15, 30)) and house.post(rule, days, at(21, 30)) and not rule["ready"]
    with pytest.raises(EngineError):
        house.save(rules, {"kind": "post", "name": "To"})
