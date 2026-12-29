"""Værmeldingen slik tavla trenger den. Ren Python, uten Home Assistant.

Værkildene gir ulike ting: noen har time for time, noen bare dager, og noen to deler per døgn. Det som mangler, regnes ut av det som finnes, eller utelates.
"""
from __future__ import annotations

from datetime import date
from typing import Any

MAX_HOURS = 48
MAX_DAYS = 7
MPS = ("NO", "SE", "DK", "FI", "IS")  # her oppgis vind i meter i sekundet
WET = ("pouring", "lightning-rainy", "lightning", "hail", "snowy-rainy", "snowy", "rainy")  # det som betyr mest, først
TO_MPS = {"m/s": 1.0, "km/h": 1 / 3.6, "mph": 0.44704, "kn": 0.514444, "ft/s": 0.3048}


def number(value: Any) -> float | None:
    try:
        return round(float(value), 1)
    except (TypeError, ValueError):
        return None


def wind(value: Any, unit: str, country: str | None) -> dict[str, Any] | None:
    speed = number(value)
    if speed is None:
        return None
    if country in MPS and unit in TO_MPS:
        speed, unit = float(value) * TO_MPS[unit], "m/s"
    return {"speed": round(speed), "unit": unit}


def is_fahrenheit(unit: str | None) -> bool:
    return bool(unit and unit.strip().upper().endswith("F"))


def hours(raw: list[dict[str, Any]], unit: str, country: str | None) -> list[dict[str, Any]]:
    out = []
    for f in raw:
        temp = number(f.get("temperature"))
        if temp is None:
            continue
        out.append({"time": f["at"].isoformat(), "temperature": f["temperature"], "condition": f.get("condition") or "cloudy", "rain": number(f.get("precipitation")),
                    "chance": number(f.get("precipitation_probability")), "wind": wind(f.get("wind_speed"), unit, country)})
    return out[:MAX_HOURS]


def main_condition(conditions: list[str]) -> str:
    """Været som sier mest om en hel dag: nedbør som varer mer enn en time, ellers det det er mest av."""
    if not conditions:
        return "cloudy"
    wet = [c for c in conditions if c in WET]
    if wet and (len(wet) > 1 or len(conditions) < 4):
        return min(wet, key=WET.index)
    rest = [{"clear-night": "sunny"}.get(c, c) for c in conditions if c not in WET] or conditions
    return max(dict.fromkeys(rest), key=rest.count)


def days(raw: list[dict[str, Any]], hourly: list[dict[str, Any]], today: date) -> list[dict[str, Any]]:
    """Dagene framover med høyeste og laveste temperatur, fra i dag."""
    found: dict[str, dict[str, Any]] = {}
    for f in raw:  # dag og natt i hver sin del slås sammen
        temp = number(f.get("temperature"))
        if temp is None:
            continue
        d = found.setdefault(f["at"].date().isoformat(), {"temps": [], "conditions": [], "night": [], "rain": None})
        d["temps"] += [t for t in (temp, number(f.get("templow"))) if t is not None]
        d["night" if f.get("is_daytime") is False else "conditions"].append(f.get("condition") or "cloudy")
        if (rain := number(f.get("precipitation"))) is not None:
            d["rain"] = (d["rain"] or 0) + rain
    per_day: dict[str, list[dict[str, Any]]] = {}
    for h in hourly:
        per_day.setdefault(h["time"][:10], []).append(h)
    for day, l in per_day.items():
        if day not in found and len(l) >= 12:  # en halv dag sier ikke nok om resten
            light = [h for h in l if 7 <= int(h["time"][11:13]) <= 21] or l
            rains = [h["rain"] for h in l if h["rain"] is not None]
            found[day] = {"temps": [h["temperature"] for h in l], "conditions": [h["condition"] for h in light], "night": [], "rain": sum(rains) if rains else None}
    out = []
    for day in sorted(d for d in found if d >= today.isoformat())[:MAX_DAYS]:
        d = found[day]
        low = min(d["temps"]) if len(d["temps"]) > 1 else None
        out.append({"date": day, "high": max(d["temps"]), "low": low, "condition": main_condition(d["conditions"] or d["night"]), "rain": None if d["rain"] is None else round(d["rain"], 1)})
    return out
