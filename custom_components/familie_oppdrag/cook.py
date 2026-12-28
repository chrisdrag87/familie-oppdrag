"""Når den som lager mat må begynne. Ren Python, uten Home Assistant."""
from __future__ import annotations

from datetime import datetime, time, timedelta
from typing import Any

LEADS = (0, 5, 10, 15, 30)


def times(now: datetime, eat: str, minutes: int) -> tuple[datetime, datetime]:
    """Når det skal lages mat, og når det skal spises, i dag."""
    at = datetime.combine(now.date(), time.fromisoformat(eat), now.tzinfo)
    return at - timedelta(minutes=minutes), at


def due(settings: dict[str, Any], now: datetime, dinner: dict[str, Any] | None, eat: str, minutes: int | None) -> str | None:
    """En nøkkel når varselet skal sendes nå. Den endrer seg når middagen flyttes eller byttes, så det varsles på nytt."""
    if not settings["on"] or not dinner or not minutes:
        return None
    start, at = times(now, eat, minutes)
    key = f"{now.date()}|{eat}|{dinner['dish']}|{dinner.get('cook') or ''}|{minutes}"
    if settings.get("again") and settings["sent"] == key:  # «Minn meg om 10 min»
        return key if datetime.fromisoformat(settings["again"]) <= now < at else None
    if settings["sent"] == key:
        return None
    # Har Home Assistant vært av, er det for sent å si fra når maten skulle vært halvferdig
    return key if start - timedelta(minutes=settings["lead"]) <= now < min(at, start + timedelta(minutes=15)) else None
