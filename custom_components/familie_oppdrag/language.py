"""Språk. Alt er skrevet på norsk, og oversettes med filene i frontend/sprak. Samme regler som i frontend/sprak.js.

Her brukes det til varsler, navn på sensorer og sidene i menyen. Feilmeldinger sendes på norsk, og oversettes på siden.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

FOLDER = Path(__file__).parent / "frontend" / "sprak"
NORWEGIAN = "nb"
SIGNS = {"EUR": "€{}", "USD": "${}", "GBP": "£{}", "AUD": "${}", "CAD": "${}", "NZD": "${}", "JPY": "¥{}", "INR": "₹{}", "BRL": "R${}", "ILS": "₪{}",
         "PLN": "{} zł", "CZK": "{} Kč", "HUF": "{} Ft", "CHF": "CHF {}"}

# Valutaer der fem er en liten sum. I de andre begynner oppdragene på én, og grensene er lavere
SMALL = ("NOK", "SEK", "DKK", "ISK", "CZK", "HUF", "JPY", "INR", "PHP", "THB", "TWD", "MXN", "ZAR", "UAH", "TRY", "RUB")
START = {"money_day_cap": 3, "money_week_cap": 15, "book_bonus_kr": 5}


def start_amounts(currency: str | None) -> dict[str, int]:
    """Beløpene et nytt barn begynner med, når de skal være andre enn de norske."""
    return {} if (currency or "NOK") in SMALL else dict(START)


def available() -> dict[str, str]:
    """Språkene som finnes: kode og navn. Leser filer, og skal kjøres utenfor hovedløkka."""
    out = {NORWEGIAN: "Norsk"}
    for path in sorted(FOLDER.glob("*.json")):
        load(path.stem)
        out[path.stem] = _words(path.stem).get("_navn", path.stem)
    return out


@lru_cache(maxsize=None)
def _words(lang: str) -> dict:
    path = FOLDER / f"{lang}.json"
    return json.loads(path.read_text("utf-8")) if re.fullmatch(r"[a-zA-Z-]{2,8}", lang) and path.is_file() else {}


@lru_cache(maxsize=None)
def load(lang: str, country: str = "") -> tuple[dict, list]:
    words = _words(lang)
    words = {**words, **words.get("_land", {}).get(country, {})}  # ord som er annerledes i landet
    patterns = []
    for key, value in words.items():
        if not key.startswith("_") and "{0}" in key:
            parts = re.split(r"(\{\d\})", key)
            rule = "".join(f"(?P<g{p[1]}>.+?)" if re.fullmatch(r"\{\d\}", p) else re.escape(p) for p in parts)
            many = bool(re.search(r"[^\d][.!?] (?=[A-ZÆØÅ«\d])", re.sub(r"\{\d\}", "X", key)))
            patterns.append((len("".join(p.strip() for p in re.split(r"\{\d\}", key))), re.compile(rule, re.DOTALL), value, many))
    return words, sorted(patterns, key=lambda p: -p[0])


def pick(wanted: str | None, system: str | None, langs: dict[str, str]) -> str:
    """Språket som brukes. «auto» følger Home Assistant, og engelsk brukes når språket ikke finnes."""
    if wanted in langs:
        return wanted
    code = str(system or "en").split("-")[0].lower()
    if code in ("nb", "no", "nn"):
        return NORWEGIAN
    return code if code in langs else "en"


_BREAK = re.compile(r"([^\d][.!?]) (?=[A-ZÆØÅ«\d])")  # mellom to setninger. «17. september» er ikke et skille


class Translator:
    def __init__(self, lang: str = NORWEGIAN, currency: str = "NOK", country: str = "") -> None:
        self.lang, self.currency = lang, currency
        self.words, self.patterns = load(lang, country) if lang != NORWEGIAN else ({}, [])

    def _money(self, n: str) -> str:
        return f"{n} kr" if self.currency in ("NOK", "SEK", "DKK", "ISK") else SIGNS.get(self.currency, "{} " + self.currency).format(n)

    def _find(self, text: str) -> str:
        if text in self.words and not text.startswith("_"):
            return self.words[text]
        title = text[:1].upper() + text[1:]
        if title != text and isinstance(self.words.get(title), str):
            value = self.words[title]
            return value[:1].lower() + value[1:]
        if _BREAK.search(text):
            if (new := self._pattern(text, True)) is not None:
                return new
            if (new := " ".join(self._find(p) for p in _BREAK.sub("\\1\n", text).split("\n"))) != text:
                return new
        if (new := self._pattern(text, False)) is not None:
            return new
        if re.search(r"[^.]\.$", text) and (new := self._find(text[:-1])) != text[:-1]:
            return new + "."
        parts = text.split(", ")
        return ", ".join(self._find(p) for p in parts) if len(parts) > 1 else text

    def _pattern(self, text: str, many: bool) -> str | None:
        """Det som settes inn, skal ikke strekke seg over flere setninger."""
        for _, rule, value, has_many in self.patterns:
            if (has_many or not many) and (m := rule.fullmatch(text)):
                return re.sub(r"\{(\d)\}", lambda x: self._find(m.group(f"g{x.group(1)}")), value)
        return None

    def __call__(self, text: str) -> str:
        if not self.words or not text:
            return text
        return re.sub(r"(?<!\d)(\d+) kr\b", lambda m: self._money(m.group(1)), self._find(text))
