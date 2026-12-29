"""Værmeldingen: time for time, dagene framover, og kilder som mangler noe av det."""
import importlib
import sys
import types
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).parents[1] / "custom_components/familie_oppdrag"
if "fo" not in sys.modules:
    package = types.ModuleType("fo")
    package.__path__ = [str(ROOT)]
    sys.modules["fo"] = package
forecast = importlib.import_module("fo.forecast")
OSLO, DAY = timezone(timedelta(hours=1)), date(2026, 12, 29)


def at(day: int, hour: int) -> datetime:
    return datetime(2026, 12, 29, hour, tzinfo=OSLO) + timedelta(days=day)


def test_hours_keep_what_the_source_has():
    raw = [{"at": at(0, 12), "temperature": 3.4, "condition": "rainy", "precipitation": 1.24, "wind_speed": 18}, {"at": at(0, 13), "temperature": None}, {"at": at(0, 14), "temperature": 2}]
    first, last = forecast.hours(raw, "km/h", "NO")
    assert first["rain"] == 1.2 and first["wind"] == {"speed": 5, "unit": "m/s"} and first["condition"] == "rainy"
    assert last["rain"] is None and last["wind"] is None and last["condition"] == "cloudy"
    assert len(forecast.hours([{"at": at(0, 0) + timedelta(hours=n), "temperature": 1} for n in range(90)], "", None)) == forecast.MAX_HOURS


def test_wind_follows_the_country():
    assert forecast.wind(10, "mph", "US") == {"speed": 10, "unit": "mph"}
    assert forecast.wind(36, "km/h", "DE") == {"speed": 36, "unit": "km/h"}
    assert forecast.wind(36, "km/h", "DK") == {"speed": 10, "unit": "m/s"}
    assert forecast.wind(None, "km/h", "NO") is None and forecast.wind("x", "", None) is None
    assert forecast.is_fahrenheit("°F") and not forecast.is_fahrenheit("°C") and not forecast.is_fahrenheit(None)


def test_days_from_daily_forecast():
    raw = [{"at": at(n, 11), "temperature": 5 + n, "templow": -n, "condition": "snowy", "precipitation": n} for n in range(-1, 9)]
    got = forecast.days(raw, [], DAY)
    assert [d["date"] for d in got][:2] == ["2026-12-29", "2026-12-30"] and len(got) == forecast.MAX_DAYS
    assert (got[1]["high"], got[1]["low"], got[1]["rain"]) == (6, -1, 1)


def test_day_and_night_become_one_day():
    raw = [{"at": at(0, 6), "temperature": 40, "is_daytime": True, "condition": "sunny"}, {"at": at(0, 18), "temperature": 25, "is_daytime": False, "condition": "snowy"}]
    assert forecast.days(raw, [], DAY) == [{"date": "2026-12-29", "high": 40, "low": 25, "condition": "sunny", "rain": None}]


def test_days_are_worked_out_from_hours():
    hourly = forecast.hours([{"at": at(0, 20) + timedelta(hours=n), "temperature": n % 7, "condition": "rainy" if n in (14, 15) else "clear-night", "precipitation": .5} for n in range(48)], "", None)
    got = forecast.days([], hourly, DAY)
    assert [d["date"] for d in got] == ["2026-12-30", "2026-12-31"]  # det er for lite igjen av i dag
    assert got[0]["condition"] == "rainy" and got[0]["rain"] == 12 and got[1]["condition"] == "sunny"
    assert forecast.days([], [], DAY) == []


def test_main_condition():
    assert forecast.main_condition([]) == "cloudy"
    assert forecast.main_condition(["sunny"] * 9 + ["rainy"]) == "sunny"
    assert forecast.main_condition(["sunny"] * 5 + ["rainy", "snowy"]) == "snowy"
