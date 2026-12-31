"""PIN for foreldrepanelet. Ingen Home Assistant-avhengigheter, så den kan testes alene.

PIN-en lagres bare som saltet scrypt-hash. En opplåsing gjelder per Home Assistant-bruker,
ligger bare i minnet (en omstart låser igjen) og løper ut etter en periode uten handlinger.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
import time
from typing import Callable

MIN_LEN = 4
MAX_LEN = 8


def valid_format(pin: str) -> bool:
    return isinstance(pin, str) and pin.isascii() and pin.isdigit() and MIN_LEN <= len(pin) <= MAX_LEN


def _derive(pin: str, salt: bytes) -> bytes:
    return hashlib.scrypt(pin.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)


def make_record(pin: str) -> dict:
    salt = secrets.token_bytes(16)
    return {"salt": salt.hex(), "hash": _derive(pin, salt).hex()}


def check_record(record: dict | None, pin: str) -> bool:
    if not record or not isinstance(pin, str):
        return False
    try:
        salt = bytes.fromhex(record["salt"])
        expected = bytes.fromhex(record["hash"])
    except (KeyError, ValueError):
        return False
    return hmac.compare_digest(_derive(pin, salt), expected)


class PinGate:
    """Holder PIN-oppføringen, hvem som er låst opp, og sperren etter for mange feil."""

    def __init__(self, record: dict | None = None, unlock_seconds: int = 600, max_fail: int = 5,
                 lock_seconds: int = 600, clock: Callable[[], float] = time.monotonic):
        self.record = record
        self.unlock_seconds = unlock_seconds
        self.max_fail = max_fail
        self.lock_seconds = lock_seconds
        self._clock = clock
        self._unlocked: dict[str, float] = {}
        self._fails: list[float] = []
        self._guard = threading.Lock()  # forsøkene kommer fra flere tråder samtidig

    @property
    def has_pin(self) -> bool:
        return bool(self.record)

    def is_unlocked(self, uid: str | None) -> bool:
        if not uid or not self.has_pin:
            return False
        exp = self._unlocked.get(uid)
        if exp is None:
            return False
        if exp <= self._clock():
            self._unlocked.pop(uid, None)
            return False
        return True

    def touch(self, uid: str | None) -> None:
        """Forleng opplåsingen etter en handling. Hentinger (polling) skal ikke kalle denne."""
        if uid and self.is_unlocked(uid):
            self._unlocked[uid] = self._clock() + self.unlock_seconds

    def unlock(self, uid: str) -> None:
        self._unlocked[uid] = self._clock() + self.unlock_seconds

    def lock(self, uid: str | None) -> None:
        if uid:
            self._unlocked.pop(uid, None)

    def locked_out(self) -> bool:
        now = self._clock()
        self._fails = [t for t in self._fails if now - t < self.lock_seconds]
        return len(self._fails) >= self.max_fail

    def set_record(self, record: dict) -> None:
        self.record = record
        self._unlocked.clear()
        self._fails.clear()

    def clear(self) -> None:
        """Fjern PIN-en (administrator-tjenesten reset_pin). Alle blir låst."""
        self.record = None
        self._unlocked.clear()
        self._fails.clear()

    def attempt(self, uid: str, pin: str) -> str:
        """Prøv en PIN. Returnerer 'ok', 'feil', 'last' (for mange forsøk) eller 'ingen_pin'."""
        if not self.has_pin:
            return "ingen_pin"
        with self._guard:  # forsøket telles før PIN-en sjekkes, så mange på en gang ikke slipper forbi sperren
            if self.locked_out():
                return "last"
            record = self.record
            self._fails.append(self._clock())
        good = check_record(record, pin)
        with self._guard:
            if good and record is self.record:  # PIN-en kan ha blitt byttet i mellomtiden
                self._fails.clear()
                self.unlock(uid)
                return "ok"
            return "last" if self.locked_out() else "feil"
