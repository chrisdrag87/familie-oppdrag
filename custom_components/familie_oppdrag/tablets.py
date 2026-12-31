"""Skjermer som ikke kan logge inn i Home Assistant, for eksempel et gammelt nettbrett på veggen. Ren Python, uten Home Assistant.

Skjermen viser en kort kode. En administrator skriver den inn i Home Assistant, og først da lages nøkkelen. Den ligger i en informasjonskapsel
på skjermen, som siden selv ikke kan lese. Hjemme lagres bare et avtrykk av den. Nøkkelen kontrolleres i hver eneste forespørsel, og kan trekkes tilbake.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from collections.abc import Callable
from typing import Any

from .engine import EngineError

COOKIE = "fo_skjerm"
MAX_AGE = 400 * 24 * 3600  # det lengste nettlesere godtar. Fornyes når skjermen er i bruk
SCOPES = ("tavle", "barn")  # hele tavla, eller bare siden til barna
LETTERS = "ACDEFHJKLMNPRTUVWXY34679"  # uten tegn som er lette å ta feil av
CODE, WAIT, MAX_WAITING, MAX = 6, 600, 20, 30


def digest(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


def tidy(code: Any) -> str:
    return "".join(c for c in str(code or "").upper() if c.isalnum())


def find(tablets: list[dict[str, Any]], cookie: str | None) -> dict[str, Any] | None:
    """Skjermen nøkkelen hører til. Avtrykkene sammenlignes på konstant tid."""
    ident, _, secret = (cookie or "")[:200].partition(".")
    got = digest(secret)
    for t in tablets:
        if t["id"] == ident and hmac.compare_digest(t["digest"], got):
            return t
    return None


def allows(tablet: dict[str, Any], scope: str, kid: str | None = None) -> bool:
    """Tavla kan vise alt. En skjerm for et barn slipper bare inn på barnesiden, og bare hos det barnet hvis det er valgt."""
    if tablet["scope"] == "tavle":
        return True
    return scope == "barn" and (not tablet.get("kid") or tablet["kid"] == kid)


class Pairing:
    """Skjermene som venter på å bli koblet til. Ligger bare i minnet, og går ut etter ti minutter."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._waiting: dict[str, dict[str, Any]] = {}  # koden er nøkkelen

    def _clean(self) -> None:
        self._waiting = {c: w for c, w in self._waiting.items() if self._clock() - w["at"] < WAIT}

    def begin(self, scope: Any, kid: str | None, sender: str) -> dict[str, str]:
        """Koden som vises på skjermen, og en hemmelighet bare skjermen kjenner. Én om gangen fra hver adresse."""
        self._clean()
        self._waiting = {c: w for c, w in self._waiting.items() if w["sender"] != sender or w["tablet"]}
        if len(self._waiting) >= MAX_WAITING:
            raise EngineError("vent", "For mange skjermer venter. Prøv igjen om ti minutter.")
        code = next(c for _ in range(1000) if (c := "".join(secrets.choice(LETTERS) for _ in range(CODE))) not in self._waiting)
        secret = secrets.token_urlsafe(32)
        self._waiting[code] = {"at": self._clock(), "digest": digest(secret), "scope": scope if scope in SCOPES else "barn", "kid": kid, "sender": sender, "tablet": None}
        return {"kode": code, "hemmelig": secret}

    def approve(self, tablets: list[dict[str, Any]], code: Any, name: Any, today: str) -> dict[str, Any]:
        """Administratoren har skrevet inn koden. Nøkkelen lages først når skjermen henter den."""
        self._clean()
        w = self._waiting.get(tidy(code))
        if w is None or w["tablet"]:
            raise EngineError("feil_kode", "Fant ingen skjerm med den koden. Se hva som står på skjermen nå, og prøv igjen.")
        if len(tablets) >= MAX:
            raise EngineError("fullt", f"Det er plass til {MAX}.")
        w["tablet"] = {"id": secrets.token_hex(4), "name": " ".join(str(name or "").split())[:40] or "Nettbrett", "scope": w["scope"], "kid": w["kid"], "added": today, "seen": None}
        return w["tablet"]

    def collect(self, tablets: list[dict[str, Any]], secret: Any) -> str | None:
        """Skjermen spør om den er godkjent. Svaret gis én gang. Kaster EngineError når koden er gått ut."""
        self._clean()
        got = digest(str(secret or "")[:200])
        code = next((c for c, w in self._waiting.items() if hmac.compare_digest(w["digest"], got)), None)
        if code is None:
            raise EngineError("utgatt", "Koden er gått ut.")
        if (tablet := self._waiting[code]["tablet"]) is None:
            return None
        del self._waiting[code]
        key = secrets.token_urlsafe(32)  # 256 bit
        tablets.append({**tablet, "digest": digest(key)})
        return f"{tablet['id']}.{key}"


def view(tablets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{k: t.get(k) for k in ("id", "name", "scope", "kid", "added", "seen")} for t in tablets]
