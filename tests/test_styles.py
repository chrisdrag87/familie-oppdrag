"""Alle stilfilene er lastet samtidig. Samme klassenavn til to ulike ting gir feil som er vanskelige å finne."""
import collections
import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag/frontend/tavle"
SHARED = ("felles", "styring", "sentral", "voksen")
LOOKS = ("huset", "kjoleskapet", "fargene", "dognet")


def plain_rules(name):
    """Klasser med en regel som gjelder overalt, for eksempel `.topp { … }`. `.sty .topp { … }` gjelder bare inne i Styring, og teller ikke."""
    text = re.sub(r"/\*.*?\*/", "", (FOLDER / f"{name}.css").read_text(encoding="utf-8"), flags=re.S)
    return {m.group(1) for group in re.findall(r"([^{}]+)\{", text) for one in group.split(",") if (m := re.fullmatch(r"\.([a-zæøå][\w-]*)", one.strip()))}


def test_class_names_are_not_used_for_two_things():
    """«Dette trenger dere» lå bak vinduet, fordi Styring hadde en egen `rtopp1`. Utseendene får endre det felles.css setter, for det er samme ting."""
    where = collections.defaultdict(list)
    for name in (*SHARED, *LOOKS):
        for c in plain_rules(name):
            where[c].append(name)
    double = {c: files for c, files in where.items() if len([f for f in files if f in SHARED]) > 1 or (len(files) > 1 and set(files) & {"styring", "sentral", "voksen"})}
    assert not double, f"gi den ene et annet navn, eller avgrens regelen: {double}"


def test_the_looks_only_use_what_the_board_offers():
    """Utseendene og sidene får verktøyene fra kjerne.js gjennom `T`. Et navn som er borte der, gir en helt tom side, og bare når det brukes."""
    core = (FOLDER / "kjerne.js").read_text(encoding="utf-8")
    offered = set(re.findall(r"(?:^|[,{])\s*(\w+):", core[core.index("\n  T = {"):core.index("\n  window.TAVLE = {")], flags=re.M)) | set(re.findall(r"\bT\.(\w+) = ", core))
    gone = {(f.name, x) for f in FOLDER.glob("*.js") for x in re.findall(r"(?<![\w.])T\.(\w+)", f.read_text(encoding="utf-8")) if x not in offered}
    assert not gone, f"finnes ikke i T i kjerne.js: {gone}"
