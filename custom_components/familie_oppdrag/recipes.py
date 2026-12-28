"""Oppskrifter: les dem fra en nettside eller en innlimt tekst, regn om porsjonene, og lag varer til handlelista. Ren Python, uten Home Assistant.

De fleste oppskriftssider legger ved oppskriften ferdig oppdelt (schema.org/Recipe), slik søkemotorene vil ha den.
"""
from __future__ import annotations

import html
import json
import math
import re
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlsplit

from . import groceries

MAX_LINES, MAX_STEPS, MAX_TEXT, MAX_INPUT = 80, 60, 1500, 20_000
MAX_PORTIONS = 40

_FRACTIONS = {"¼": .25, "½": .5, "¾": .75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": .125}
_NICE = ((0, ""), (.25, "¼"), (1 / 3, "⅓"), (.5, "½"), (2 / 3, "⅔"), (.75, "¾"), (1, ""))
_NUM = r"(?:\d+\s+\d/\d|\d+\s*[¼½¾⅓⅔⅛]|\d+/\d+|\d+(?:[.,]\d+)?|[¼½¾⅓⅔⅛])"
_METRIC = r"kg|hg|gr?|gram|liter|litre?s?|l|dl|cl|ml"
_SPOONS = (r"ss|ts|spsk|tsk|spiseskje(?:er)?|teskje(?:er)?|krm|kryddermål|tbsps?|tsps?|tablespoons?|teaspoons?|cups?|klyper?|knivspiss|knsp|nype|neve(?:r|fuller)?|håndfull|håndfuld|"
           r"pinch(?:es)?|handfuls?|dash(?:es)?|fedd|fed|båt(?:er)?|cloves?|stilk(?:er|e)?|stalks?|sticks?|skiver?|slices?|rashers?|kvist(?:er|e)?|sprigs?|blad(?:er)?|dråper?|bit(?:er)?|cm|ark|stang|stenger")
_COUNT = r"stk|styk|stykker|pcs|pieces?"
_PACKS = (r"potter?|pakker?|pk|poser?|bokser?|boks|flasker?|glass|glas|bunt(?:er)?|bundter?|bundt|kartong(?:er)?|beger|bæger|beg(?:re)?|ds|dåser?|bakker?|tuber?|ruller?|packs?|packets?|bags?|cans?|tins?|jars?|bottles?|box|boxes|bunch(?:es)?|lbs?|oz")
_LINE = re.compile(rf"^(?P<about>(?:ca|cirka|omtrent|about|approx)\.?\s*)?(?P<n>{_NUM})(?:\s*(?:-|–|til|to)\s*(?P<m>{_NUM}))?\s*(?:(?P<unit>{_METRIC}|{_SPOONS}|{_COUNT}|{_PACKS})\b\.?)?\s*(?P<rest>.*)$", re.IGNORECASE)
_LOOSE = re.compile(rf"^(?:en |et |ei |a )?(?P<unit>{_SPOONS}|{_COUNT}|{_PACKS})\b\.?\s+(?P<rest>.+)$", re.IGNORECASE)

# Slik varen er gjort klar, hører ikke hjemme på handlelista
_READY = (r"(?:fin|grov|ny|fersk)?(?:hakket|hakkede|revet|revne|kvernet|malt|malte|strimlet|kuttet|kuttede|skåret|presset|klippet|banket)|romtemperert[e]?|sammenvisp(?:et|ede)|visp(?:et|ede)|lettpisket|smeltet|avkjølt|kaldt?|kalde|lunken[t]?|hardkokte?|rå|hele?|"
          r"varmt?|kokende|kokte?|kokt|skrelte?|skrellet|rensede?|renset|store?|små|middels|ekstra|god[et]?|litt|noen|frisk[et]?|nøytral|evt\.?|eventuelt|"
          r"(?:fint|groft|frisk|friskkværnet|let)?\s?(?:hakkede?|revet|revne|kværnet|snittede?|skiveskårne?)|stødt|smeltede?|pisket|blødt?|koldt?|kogende|"
          r"(?:finely |freshly |roughly |coarsely |thinly )?(?:chopped|grated|ground|sliced|crushed|minced|diced|beaten|melted|softened|peeled|shredded)|large|small|medium|cold|warm|hot(?! honey| sauce| dog)|boiling|some|a little|a few|lean|extra|fresh|ekstra virgin|extra virgin")
_READY_RE = re.compile(rf"^(?:{_READY})\s+", re.IGNORECASE)
_CUT = re.compile(r"\s*(?:\(|,|;|\*| – | - |\s(?:i|in) (?:skiver?|ringer?|biter?|strimler?|terninger?|båter?|staver?|skiver|tern|strimler|slices|rings|cubes|strips)\b|\s(?:eller|or|samt|torn|cut|plus|pluss|etter smak|efter smag|to taste|to serve|for serving|for dusting|for frying)\b"
                  r"|\s(?:til|for the|to) (?:steking|stegning|servering|pynt|toppen|formen|pensling|pynting|baking|garnish|serve|drizzle|å |at |dish|top|bakeplaten|panna|smak)).*$", re.IGNORECASE)
_NOT_BOUGHT = {"vann", "vand", "water", "salt", "pepper", "peber", "flaksalt", "havsalt", "salt og pepper", "salt & pepper", "salt og peber", "salt and pepper", "sort pepper", "sort peber", "black pepper", "sea salt", "salt og nykvernet pepper"}
_EGGS = re.compile(r"^(?:eggeplommer?|eggehviter?|æggeblommer?|æggehvider?|egg yolks?|egg whites?)$", re.IGNORECASE)

_ING = r"(?:ingredienser|ingredients|dette trenger du|du trenger|dette skal du bruge|det skal du bruge|what you need|you will need)"
_HOW = r"(?:fram?gangsmåten?|fremgangsmåten?|framgangsmåte|slik gjør du(?: det)?|tilberedning|oppskrift|fremgangsmåde|sådan gør du|instructions|directions|method|steps|preparation|how to make it)"
_SERVES = re.compile(r"(?:(?:til|for|serves|serverer|makes|porsjoner|portioner|servings|personer|antall personer)\s*:?\s*(\d{1,2})\b|(\d{1,2})\s*(?:porsjoner|porsjon|personer|pers\b|portioner|portion|servings|people))", re.IGNORECASE)


# ---------- tall ----------
def number(text: str) -> float:
    text = text.strip().replace(",", ".")
    if m := re.fullmatch(r"(?:(\d+)\s+)?(\d+)/(\d+)", text):
        return int(m[1] or 0) + int(m[2]) / max(1, int(m[3]))
    if text and text[-1] in _FRACTIONS:
        return float(text[:-1].strip() or 0) + _FRACTIONS[text[-1]]
    return float(text)


def show(value: float, unit: str = "") -> str:
    """Et tall slik man ville sagt det på kjøkkenet: 1 ½ dl, 350 g, 1,2 kg."""
    unit = unit.lower()
    if unit in ("g", "gr", "gram", "ml"):
        return str(int(round(value / 5) * 5) if value >= 50 else max(1, round(value)))
    if unit in ("kg", "l", "liter", "litre", "liters", "litres"):
        return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    if value >= 12:
        return str(round(value))
    if value > 1 and re.fullmatch(_COUNT, unit or "stk"):  # ingen deler et egg i fire
        value = round(value * 2) / 2
    whole = math.floor(value + 1e-6)
    part, sign = min(_NICE, key=lambda x: abs(value - whole - x[0]))
    if part == 1:
        whole, sign = whole + 1, ""
    if not whole and not sign:
        return "¼" if value > .05 else "0"
    return " ".join(x for x in (str(whole) if whole else "", sign) if x)


def scale(line: str, factor: float) -> str:
    """«400 g kjøttdeig» for halvannen gang så mange er «600 g kjøttdeig»."""
    m = _LINE.match(line)
    if not m or (abs(factor - 1) < 1e-6 and not re.search(r"[.,]", m["n"])):  # «0,25 potte» leses bedre som «¼ potte»
        return line
    a, unit = number(m["n"]) * factor, m["unit"] or ""
    amount = show(a, unit) + (f"–{show(number(m['m']) * factor, unit)}" if m["m"] else "")
    return " ".join(x for x in ((m["about"] or "").strip(), amount, unit, m["rest"]) if x)


# ---------- handleliste ----------
def _exact(value: float) -> str:
    """Retten husker det nøyaktige, så to middager med en kvart potte hver blir én potte. Handlelista runder opp (groceries.whole)."""
    return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",") or "0"


def item(line: str, factor: float = 1) -> tuple[str, str] | None:
    """Varen man kjøper for denne linja, med mengde. None når alle har det hjemme, som vann og salt."""
    m, unit, amount = _LINE.match(line), "", ""
    if m:
        name, unit, value = m["rest"], (m["unit"] or "").lower(), number(m["m"] or m["n"]) * factor
    elif loose := _LOOSE.match(line):
        name, unit, value = loose["rest"], loose["unit"].lower(), 0.0
    else:
        name, value = line, 0.0
    name = re.sub(r"^(?:av|of|med|eller|og|or|and)\s+", "", re.sub(r"\s+", " ", name).strip(), flags=re.IGNORECASE)
    name = re.sub(r"^\w+-\s+(?:eller|og|or|and)\s+", "", name, flags=re.IGNORECASE)  # «ris- eller eplecidereddik»
    if groceries.key(name) not in groceries.KNOWN:  # «hakkede tomater» er en vare, «hakket løk» er det ikke
        name = _CUT.sub("", name).strip(" .:")
        while groceries.key(name) not in groceries.KNOWN and (short := _READY_RE.sub("", name)) != name:
            name = short
        fresh = re.match(r"fersk[et]?\s+(.+)$", name, re.IGNORECASE)
        if fresh and groceries.KNOWN.get(groceries.key(fresh[1]), ("",))[0] == "frukt":  # men fersk pasta er noe annet enn pasta
            name = fresh[1]
    if not name or groceries.key(name) in _NOT_BOUGHT or re.fullmatch(r"salt (?:og|and|&) .{0,20}(?:pepper|peber)", name, re.IGNORECASE):
        return None
    if _EGGS.match(name):
        name, unit = {"æ": "Æg", "e": "Egg"}[name[0].lower()] if " " not in name else "Eggs", "stk"
    if m:
        if re.fullmatch(_SPOONS, unit, re.IGNORECASE):
            pass  # man kjøper ikke to spiseskjeer olje
        elif not unit or re.fullmatch(_COUNT, unit, re.IGNORECASE):
            amount = _exact(value)
        elif re.fullmatch(_METRIC, unit, re.IGNORECASE):
            unit = {"gr": "g", "gram": "g", "liter": "l", "litre": "l", "liters": "l", "litres": "l"}.get(unit, unit)
            amount = f"{f'{value:.2f}'.rstrip('0').rstrip('.').replace('.', ',') if unit not in ('g', 'ml') else show(value, unit)} {unit}"
        else:
            amount = f"{_exact(value)} {unit}"
    return name[:1].upper() + name[1:60], amount


def shopping(lines: list[dict[str, str]], factor: float = 1) -> list[str]:
    """Varene til hele oppskriften. Samme vare to steder blir én."""
    out: dict[str, tuple[str, str]] = {}
    for line in lines:
        if got := item(line["text"], factor):
            name, amount = got
            k = groceries.key(name)
            if k in out:
                before = out[k][1]
                amount = groceries.add_amount(before, amount) if before and amount else before or amount
                name = out[k][0]
            out[k] = (name, amount)
    return [groceries.text(n, a) for n, a in out.values()]


# ---------- lesing ----------
def plain(value: Any) -> str:
    text = re.sub(r"<\s*(?:br|/p|/li|/div)\b[^>]*>", "\n", str(value or ""), flags=re.IGNORECASE)
    text = html.unescape(html.unescape(re.sub(r"<[^>]{0,2000}>", "", text)))
    text = re.sub(r"[\u200b-\u200f\u2028-\u202e\ufeff\u00ad]", "", text)
    text = re.sub(r"\*{2,}|_{2,}|(?m:^#{1,6} )", "", text)  # noen sider har med tegnene for fet skrift og overskrifter
    text = re.sub(r"\*(\S[^*\n]*?\S)\*", r"\1", text)
    text = re.sub(r"\[([^\]\n]{1,200})\]\(https?://[^)\s]{1,500}\)", r"\1", text)
    return re.sub(r"[^\S\n]+", " ", text).strip()


def _first(value: Any) -> Any:
    return value[0] if isinstance(value, list) and value else value


def _word(value: Any) -> str:
    value = _first(value)
    return plain(value.get("name") or value.get("text") if isinstance(value, dict) else value)


def _picture(value: Any, base: str) -> str | None:
    value = _first(value)
    value = _first(value.get("url") or value.get("contentUrl")) if isinstance(value, dict) else value
    url = urljoin(base, html.unescape(str(value or "")).strip())
    return url if value and url.startswith(("https://", "http://")) else None


def _minutes(value: Any) -> int | None:
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:[\d.]+S)?)?", str(_first(value) or "").strip().upper())
    total = (int(m[1] or 0) * 24 + int(m[2] or 0)) * 60 + int(m[3] or 0) if m else 0
    return total or None


def _portions(value: Any) -> int | None:
    m = re.search(r"\d+", " ".join(str(v) for v in value) if isinstance(value, list) else str(value or ""))
    return int(m[0]) if m and 0 < int(m[0]) <= MAX_PORTIONS else None


def _bullet(text: str) -> str:
    return re.sub(r"^\s*(?:[-–—*•·▢☐]\s*|\d{1,2}[.)]\s+)", "", text).strip()


def _lines(raw: list[str]) -> list[dict[str, str]]:
    """Ingrediensene. «Til sausen:» blir en overskrift for det som kommer etter."""
    out, group = [], ""
    for text in raw:
        text = re.sub(r"\s+", " ", re.sub(r"^\s*(?:[-–—*•·▢☐])\s*", "", text)).replace(" ,", ",").strip()
        if not text:
            continue
        if text.endswith(":") and not re.match(r"\d", text):
            group = text.rstrip(": ")
            continue
        out.append({"group": group[:60], "text": text[:200]})
    return out[:MAX_LINES]


def _steps(value: Any, group: str = "") -> list[dict[str, str]]:
    if isinstance(value, dict):
        inner = value.get("itemListElement")
        if inner and "text" not in value:
            return _steps(inner, plain(value.get("name")) if "Section" in str(value.get("@type")) else group)
        return _steps(value.get("text") or value.get("name"), group)
    if isinstance(value, list):
        return [s for v in value for s in _steps(v, group)]
    return [{"group": group[:60], "text": t[:MAX_TEXT]} for line in plain(value).split("\n") if (t := _bullet(line))]


def _find(node: Any, depth: int = 0) -> dict[str, Any] | None:
    if depth > 6:
        return None
    if isinstance(node, dict):
        kind = node.get("@type")
        if "Recipe" in (kind if isinstance(kind, list) else [kind]) and (node.get("recipeIngredient") or node.get("ingredients") or node.get("recipeInstructions")):
            return node
        node = [v for v in node.values() if isinstance(v, (dict, list))]
    if isinstance(node, list):
        return next((got for n in node if (got := _find(n, depth + 1))), None)
    return None


class _Marked(HTMLParser):
    """Eldre sider merker oppskriften i selve teksten (itemprop)."""

    VOID = {"br", "img", "meta", "link", "input", "hr", "source", "wbr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.found: dict[str, list[str]] = {}
        self.open: list[list[Any]] = []
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        self._in_title = tag == "title"
        if tag == "meta" and a.get("property") == "og:image":
            self.found.setdefault("og", []).append(a.get("content") or "")
        prop = (a.get("itemprop") or "").split(" ")[0]
        if prop and (a.get("content") or tag in self.VOID):
            self.found.setdefault(prop, []).append(a.get("content") or a.get("src") or a.get("href") or "")
            prop = ""
        if tag not in self.VOID:
            self.open.append([tag, prop, []])
        elif tag == "br":
            self.handle_data("\n")

    def handle_endtag(self, tag: str) -> None:
        self._in_title = False
        if not any(o[0] == tag for o in self.open):
            return
        while self.open:
            name, prop, text = self.open.pop()
            if prop:
                self.found.setdefault(prop, []).append("".join(text))
            if name in ("li", "p", "div"):
                for o in self.open:
                    o[2].append("\n")
            if name == tag:
                return

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        for o in self.open:
            if o[1]:
                o[2].append(data)


def site(url: str) -> str:
    return re.sub(r"^www\.", "", urlsplit(url).hostname or "")


def _done(name: str, lines: list[dict[str, str]], steps: list[dict[str, str]], portions: int | None, **more: Any) -> dict[str, Any] | None:
    if not lines and not steps:
        return None
    return {"name": re.sub(r"\s+", " ", name).strip()[:80], "lines": lines, "steps": steps[:MAX_STEPS], "portions": portions, "minutes": None, "picture": None, "url": None, "site": None, **more}


def from_page(page: str, url: str) -> dict[str, Any] | None:
    """Oppskriften på en nettside, eller None når siden ikke legger den ved."""
    base = {"url": url, "site": site(url)}
    for raw in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page, re.DOTALL | re.IGNORECASE):
        try:
            data = json.loads(re.sub(r"^\s*(?://)?<!\[CDATA\[|(?://)?\]\]>\s*$", "", raw).strip(), strict=False)
        except (ValueError, RecursionError):
            continue
        if node := _find(data):
            lines = node.get("recipeIngredient") or node.get("ingredients") or []
            if isinstance(lines, str):
                lines = plain(lines).split("\n") if "\n" in plain(lines) else lines.split(",")
            total = _minutes(node.get("totalTime")) or (_minutes(node.get("prepTime")) or 0) + (_minutes(node.get("cookTime")) or 0) or None
            got = _done(_word(node.get("name")), _lines([plain(x) for x in lines if isinstance(x, (str, int, float))]), _steps(node.get("recipeInstructions")),
                        _portions(node.get("recipeYield") or node.get("yield")), minutes=total, picture=_picture(node.get("image"), url), **base)
            if got and got["name"]:
                return got
    marked = _Marked()
    marked.feed(page)
    f = marked.found
    lines = _lines([plain(x) for x in f.get("recipeIngredient") or f.get("ingredients") or []])
    if not lines:
        return None
    return _done(plain(_first(f.get("name")) or marked.title), lines, _steps(f.get("recipeInstructions") or []), _portions(f.get("recipeYield")),
                 minutes=_minutes(f.get("totalTime")), picture=_picture(f.get("image") or f.get("og"), url), **base)


def _ingredient(text: str) -> bool:
    return len(text) <= 90 and bool(_LINE.match(text) or _LOOSE.match(text)) and not re.match(r"\d{1,2}[.)]\s", text)


def from_text(text: str) -> dict[str, Any] | None:
    """En oppskrift som er limt inn. Overskriftene brukes når de finnes. Ellers er korte linjer med mengder ingredienser."""
    rows = [re.sub(r"\s+", " ", r).strip() for r in plain(text[:MAX_INPUT]).split("\n")]
    rows = [r for r in rows if r]
    if not rows:
        return None
    name, portions, lines, steps, part = "", None, [], [], ""
    marked = any(re.fullmatch(rf"{_ING}\b.{{0,40}}", r, re.IGNORECASE) for r in rows)
    for row in rows:
        serves = _SERVES.search(row) if len(row) < 60 and portions is None else None
        if serves:
            portions = _portions(serves[1] or serves[2])
        if re.fullmatch(rf"{_ING}\b.{{0,40}}", row, re.IGNORECASE):
            part = "ing"
        elif re.fullmatch(rf"{_HOW}\s*:?", row, re.IGNORECASE) and (name or part):
            part = "how"
        elif not name and not _ingredient(_bullet(row)) and len(row) <= 90 and not part:
            name = row
        elif serves and len(row) < 40 and not _ingredient(row):
            continue
        elif part == "ing" or (part != "how" and not marked and (_ingredient(_bullet(row)) and not steps or row.endswith(":") and len(row) < 50)):
            lines.append(row)
        elif part == "how" or (lines and not marked):
            steps.append({"group": "", "text": _bullet(row)[:MAX_TEXT]})
    return _done(name, _lines([_bullet(x) if re.match(r"\s*[-–*•]", x) else x for x in lines]), [s for s in steps if s["text"]], portions)


def link(text: str) -> str | None:
    """Lenken i det som ble limt inn. Telefoner legger gjerne ved litt tekst når noe deles."""
    m = re.search(r"https?://[^\s<>\"']+", text)
    if m and len(text) < len(m[0]) + 300:
        return m[0].rstrip(").,")
    m = re.fullmatch(r"\s*((?:[\w-]+\.)+[a-zæøå]{2,}/\S*)\s*", text, re.IGNORECASE)
    return f"https://{m[1]}" if m else None
