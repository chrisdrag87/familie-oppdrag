"""Tavla som et abonnement for kalenderen på telefonen (.ics). Ren Python, uten Home Assistant.

Bare det tavla lager selv er med. Avtaler fra familiens egne kalendere sendes aldri ut igjen.
"""
from __future__ import annotations

import hashlib
from datetime import UTC, date, datetime, timedelta
from typing import Any

PARTS = ("skole", "fri", "middag", "avfall")


def _text(value: Any) -> str:
    return str(value or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", "").replace("\n", "\\n")


def _fold(line: str) -> str:
    """Linjer i en .ics er høyst 75 byte. En bokstav må aldri deles i to."""
    out, now = [], b""
    for ch in line:
        raw = ch.encode()
        if len(now) + len(raw) > (73 if out else 75):
            out.append(now.decode())
            now = b""
        now += raw
    out.append(now.decode())
    return "\r\n ".join(out)


def build(name: str, items: list[dict[str, Any]], now: datetime) -> str:
    """items: title, start og end som dato (hele dagen, end er dagen etter) eller tidspunkt med tidssone."""
    stamp = now.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//familie-oppdrag//Familietavla//NO", "CALSCALE:GREGORIAN", "METHOD:PUBLISH", f"X-WR-CALNAME:{_text(name)}", "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H"]
    for x in items:
        uid = hashlib.sha256(f"{x['kind']}|{x['start']}|{x['title'] if x['kind'] != 'middag' else ''}".encode()).hexdigest()[:32]
        lines += ["BEGIN:VEVENT", f"UID:{uid}@familie-oppdrag", f"DTSTAMP:{stamp}"]
        for key in ("start", "end"):
            v = x[key]
            lines.append(f"DT{key.upper()};VALUE=DATE:{v:%Y%m%d}" if not isinstance(v, datetime) else f"DT{key.upper()}:{v.astimezone(UTC):%Y%m%dT%H%M%SZ}")
        lines += [f"SUMMARY:{_text(x['title'])}", "TRANSP:TRANSPARENT", "END:VEVENT"]
    return "\r\n".join(_fold(x) for x in (*lines, "END:VCALENDAR")) + "\r\n"


def whole_days(first: str, last: str) -> dict[str, date]:
    return {"start": date.fromisoformat(first), "end": date.fromisoformat(last) + timedelta(days=1)}
