"""Tømmedager for avfall. Ren Python, uten Home Assistant.

Dagene kommer fra en kalender eller sensorer i Home Assistant, fra renovasjonen der familien bor, eller fra en plan familien legger inn selv.
"""
from __future__ import annotations

import json
import re
from collections.abc import Awaitable, Callable
from datetime import date, datetime, timedelta, tzinfo
from typing import Any

from .board import as_day, clean
from .engine import EngineError

# Navnet på norsk, fargen på dunken og ordene som kjenner den igjen. Rekkefølgen teller: det mest bestemte først.
KINDS: dict[str, tuple[str, str, str]] = {
    "farlig": ("Farlig avfall", "#c62f2f", r"farlig|hazard|schadstoff|farligt|batter"),
    "hage": ("Hageavfall", "#8a6a3a", r"hage|garden|garten|yard|grün|gruen|trädgård|have(?=affald)|green waste|gft-tuin|snoei"),
    "tre": ("Juletre", "#2f7a48", r"juletre|christmas|weihnacht|tannenb|julgran|kerst"),
    "tekstil": ("Tekstiler", "#c0307a", r"tekstil|textil|textile|klær|clothes|kleider"),
    "glass": ("Glass og metall", "#1f8a8a", r"glass|glas|metal|blik"),
    "mat": ("Matavfall", "#5a9a34", r"mat(?=avfall|rest|\b)|\bmat|food|organic|\bbio|kompost|compost|madaffald|gft"),
    "papir": ("Papp og papir", "#2f7fd1", r"papir|papp|paper|papier|pappe|karton|cardboard|papper|pap\b"),
    "plast": ("Plastemballasje", "#8a4fc4", r"plast|plastic|gelb|yellow|pmd|wertstoff|recycl|resirk|gjenvinn|emballasje|verpack|packag"),
    "rest": ("Restavfall", "#454d55", r"rest|general|residual|refuse|rubbish|trash|garbage|household|hushåll|husholdning|black bin"),
    "annet": ("Annet", "#6d7680", r"(?!x)x"),
}
ORDER = ("rest", "mat", "papir", "plast", "glass", "hage", "farlig", "tekstil", "tre", "annet")  # slik de vises når familien velger
TRV = "https://trv.no/wp-json/wasteplan/v2/"  # Trondheim Renholdsverk
RIR = "https://www.rir.no/actions/rir/"  # Molde, Hustadvika, Aukra, Gjemnes og Rauma. Ikke et dokumentert grensesnitt, men det kalenderen på rir.no bruker
WHO = {"trv": "Trondheim Renholdsverk", "rir": "RIR"}
AHEAD, RIR_DAYS, RIR_MAX = 90, 42, 16
MAX_PLANS = 12
DAY_UNITS = ("", "d", "day", "days", "dag", "dager", "dage", "dagar", "tage", "dagen", "jours")  # enheten på en sensor som teller ned


def kind_of(name: str) -> str:
    return next((k for k, (_, _, words) in KINDS.items() if re.search(words, name, re.IGNORECASE)), "annet")


def tidy(name: Any) -> str:
    """«Matavfall- OBS! NY APP» blir «Matavfall»."""
    text = re.split(r"\bOBS\b|\bNB\b\s*!|\(", str(name or ""), maxsplit=1)[0]
    return clean(text.strip(" -–,.:"), 40) or "Avfall"


def item(day: str, name: Any, colors: dict[str, str], kind: str | None = None) -> dict[str, str]:
    title = tidy(name)
    kind = kind if kind in KINDS else kind_of(title)
    return {"date": day, "name": title, "kind": kind, "color": colors.get(kind) or KINDS[kind][1]}


def read_state(state: Any, today: date, tz: tzinfo, unit: Any = None, month_first: bool = False) -> str | None:
    """Neste tømming fra en sensor: en dato, en dato med klokkeslett, eller hvor mange dager det er igjen. None når det ikke er til å forstå."""
    text = str(state or "").strip()
    if re.fullmatch(r"\d{1,3}([.,]0+)?", text) and str(unit or "").strip().casefold() in DAY_UNITS:
        return (today + timedelta(days=int(re.split(r"[.,]", text)[0]))).isoformat()
    try:
        if re.match(r"\d{4}-\d{2}-\d{2}", text):
            moment = datetime.fromisoformat(text)
            return (moment.astimezone(tz) if moment.tzinfo else moment).date().isoformat()
        if m := re.match(r"(\d{1,2})([./-])(\d{1,2})\2(\d{4})(?!\d)", text):
            a, b = int(m[1]), int(m[3])
            return (date(int(m[4]), a, b) if month_first and m[2] == "/" else date(int(m[4]), b, a)).isoformat()
    except ValueError:
        pass
    return None


def trv_search(text: Any) -> tuple[str, str, dict[str, Any]]:
    text = clean(text, 60)
    if len(text) < 3:
        raise EngineError("mangler_adresse", "Skriv adressen, for eksempel Storgata 1.")
    return "GET", TRV + "adress", {"params": {"s": text}}


def read_trv_search(data: Any) -> list[dict[str, str]]:
    return [{"id": x["id"], "name": clean(x.get("adresse"))} for x in data or [] if isinstance(x, dict) and re.fullmatch(r"[0-9a-f-]{36}", str(x.get("id")))][:10]


def trv_plan(ident: str, today: date) -> tuple[str, str, dict[str, Any]]:
    if not re.fullmatch(r"[0-9a-f-]{36}", str(ident)):
        raise EngineError("ukjent_adresse", "Ukjent adresse.")
    return "GET", f"{TRV}calendar/{ident}", {"params": {"from": today.isoformat(), "to": (today + timedelta(days=90)).isoformat()}}


def read_trv_plan(data: Any) -> list[dict[str, str]]:
    out = {(as_day(str(x.get("dato"))[:10]), tidy(x.get("fraksjon"))) for x in (data or {}).get("calendar") or []}
    return [{"date": d, "name": n} for d, n in sorted(out)]


def source_of(ident: Any) -> str:
    """Hvem adressen er fra. Det ses på formen: Trondheim bruker en UUID, RIR et langt tall."""
    return "rir" if re.fullmatch(r"\d{10,30}", str(ident)) else "trv"


def rir_search(text: Any) -> tuple[str, str, dict[str, Any]]:
    return "GET", RIR + "location/get-address-suggestion", {"params": {"query": trv_search(text)[2]["params"]["s"]}}


def read_rir_search(data: Any) -> list[dict[str, str]]:
    found = (data or {}).get("Options") if isinstance(data, dict) else None
    return [{"id": str(x["Id"]), "name": clean(x.get("Text"))} for x in found or [] if isinstance(x, dict) and re.fullmatch(r"\d{10,30}", str(x.get("Id")))][:10]


def rir_days(ident: str, first: date, last: date) -> tuple[str, str, dict[str, Any]]:
    if source_of(ident) != "rir":
        raise EngineError("ukjent_adresse", "Ukjent adresse.")
    return "GET", RIR + "content/get-pickup-dates-by-address-id", {"params": {"addressId": str(ident), "date": json.dumps({"title": "", "dateFrom": first.isoformat(), "date": last.isoformat()}, separators=(",", ":"))}}


def read_rir_days(page: Any) -> list[dict[str, str]]:
    """Svaret er et stykke av nettsiden deres: først hva som hentes, så dagen."""
    text = str(page or "")
    if "collectionCalendar" not in text:
        raise EngineError("ikke_kontakt", "Får ikke kontakt med RIR nå. Prøv igjen om litt.")  # siden er bygget om, eller det er noe annet enn svaret
    out: set[tuple[str, str]] = set()
    names: list[str] = []
    for part, value in re.findall(r'class="collectionCalendar__(fraction-text|date-text)"[^>]*>([^<]*)<', text):
        value = value.strip(" ,\r\n\t")
        if part == "fraction-text":
            names.append(value)
            continue
        if m := re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{2}|\d{4})", value):
            day = as_day(f"{int(m[3]) % 100 + 2000}-{int(m[2]):02d}-{int(m[1]):02d}")
            out |= {(day, tidy(n)) for n in names if n}
        names = []
    return [{"date": d, "name": n} for d, n in sorted(out)]


async def rir_plan(ident: str, today: date, ask: Callable[[tuple[str, str, dict[str, Any]]], Awaitable[Any]]) -> list[dict[str, str]]:
    """RIR svarer med høyst to dager om gangen, og med ingenting når det bare er én dag i perioden.

    Derfor spørres det om seks uker om gangen, videre fra den siste dagen som ble funnet. Et tomt svar prøves en gang til
    med den siste dagen i perioden, så det er to. Lange perioder brukes ikke, for da kan en dag i midten mangle.
    """
    found: dict[tuple[str, str], dict[str, str]] = {}
    end, start, last = today + timedelta(days=AHEAD), today, None
    for _ in range(RIR_MAX):
        got = read_rir_days(await ask(rir_days(ident, start, start + timedelta(days=RIR_DAYS))))
        if not got:  # kan være én dag alene. Ta med dagen før, eller to uker til når det ikke er noen
            first, length = (last, RIR_DAYS) if last else (start, RIR_DAYS + 14)
            got = read_rir_days(await ask(rir_days(ident, first, first + timedelta(days=length))))
        new = [x for x in got if x["date"] >= today.isoformat() and (last is None or x["date"] > last.isoformat())]
        for x in new:
            found[x["date"], x["name"]] = x
        if new:
            last = date.fromisoformat(max(x["date"] for x in new))
            start = last + timedelta(days=1)
        else:  # ingenting her: hopp videre
            start, last = start + timedelta(days=RIR_DAYS), None
        if start >= end:
            break
    return [found[k] for k in sorted(found) if k[0] <= end.isoformat()]


def read_plan(body: dict[str, Any]) -> dict[str, Any]:
    """En plan familien legger inn selv: hva som hentes, en dag det hentes, og hvor mange uker det er mellom."""
    kind = body.get("kind")
    if kind not in KINDS:
        raise EngineError("ukjent_avfall", "Velg hva som hentes.")
    try:
        weeks = int(body.get("weeks") or 1)
    except (TypeError, ValueError):
        weeks = 0
    if not 1 <= weeks <= 26:
        raise EngineError("ugyldig_plan", "Velg hvor ofte det hentes.")
    return {"kind": kind, "name": clean(body.get("name"), 40) or KINDS[kind][0], "first": as_day(body.get("first")), "weeks": weeks}


def expand(plans: list[dict[str, Any]], first: date, days: int) -> list[dict[str, str]]:
    out, last = [], first + timedelta(days=days)
    for p in plans:
        start, step = date.fromisoformat(p["first"]), p["weeks"] * 7
        day = start + timedelta(days=max(0, -(-(first - start).days // step)) * step)
        while day < last:
            out.append({"date": day.isoformat(), "name": p["name"], "kind": p["kind"]})
            day += timedelta(days=step)
    return out


def merge(items: list[dict[str, str]], first: date, days: int, colors: dict[str, str]) -> list[dict[str, str]]:
    """Alt som hentes i perioden, uten dobbelt når to kilder sier det samme."""
    low, high = first.isoformat(), (first + timedelta(days=days)).isoformat()
    seen: dict[tuple[str, str], dict[str, str]] = {}
    for x in items:
        if low <= x["date"] < high:
            y = item(x["date"], x["name"], colors, x.get("kind"))
            seen.setdefault((y["date"], y["name"].casefold() if y["kind"] == "annet" else y["kind"]), y)
    return sorted(seen.values(), key=lambda x: (x["date"], x["name"]))
