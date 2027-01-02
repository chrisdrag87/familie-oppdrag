#!/usr/bin/env python3
"""Lager demoen som ligger på GitHub Pages: den ekte koden, kjørt i nettleseren med Pyodide.

    npm pack pyodide@314.0.8 && tar xzf pyodide-314.0.8.tgz
    python3 tools/web/build.py package _site
    python3 -m http.server -d _site
"""
import ast
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CODE = ROOT / "custom_components/familie_oppdrag"
PURE = ("engine", "board", "adults", "school", "groceries", "transport", "waste", "pictures", "language", "doubles", "feed", "trips", "recipes", "house", "mail", "stay", "places", "cook", "tablets", "rooms", "central", "mealie")


def zone(name: str) -> bytes:
    try:
        import tzdata
        return (Path(tzdata.__file__).parent / "zoneinfo" / name).read_bytes()
    except ImportError:
        return (Path("/usr/share/zoneinfo") / name).read_bytes()


def without_worker(site: Path) -> None:
    """Nettleseren inne i Facebook og andre apper har ikke service worker. Da ligger filene her, og lett.js henter resten fra den ytre siden."""
    light, front = site / "lett", CODE / "frontend"
    shutil.copytree(front, light)
    shutil.copy(HERE / "lett.js", light)
    source = ast.parse((ROOT / "tools/demo.py").read_text(encoding="utf-8"))
    parent = next(n.value.value for n in source.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PARENT")
    for old, new in (('"/tavle/"', '"./"'), ("window.SET=SETT", "window.SET=window.FO_SETT()"), ('"/panel.js"', '"panel.js"')):
        assert old in parent, old
        parent = parent.replace(old, new)
    for name, page in (("index.html", (front / "tavle.html").read_text(encoding="utf-8")), ("barn.html", (front / "barn.html").read_text(encoding="utf-8")), ("voksen.html", parent)):
        start = page.index("<meta")
        (light / name).write_text(page[:start] + '<script src="lett.js"></script>' + page[start:], encoding="utf-8")
    (light / "tavle.html").unlink()
    core, old = (light / "tavle/kjerne.js").read_text(encoding="utf-8"), "ferdig(API + sti); return;"
    assert old in core, old
    (light / "tavle/kjerne.js").write_text(core.replace(old, "window.FO_BILDE(API + sti, ferdig); return;"), encoding="utf-8")


def main(pyodide: Path, site: Path) -> None:
    shutil.rmtree(site, ignore_errors=True)
    (site / "pyodide").mkdir(parents=True)
    for name in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"):
        shutil.copy(pyodide / name, site / "pyodide" / name)
    for name in ("index.html", "sw.js", "run.py"):
        shutil.copy(HERE / name, site / name)
    shutil.copy(CODE / "frontend/tavle/fredoka.woff2", site)
    shutil.copy(CODE / "brand/icon.png", site)
    shutil.copy(ROOT / "docs/img/en/tavla.png", site)
    shutil.copytree(HERE / "utseender", site / "utseender")
    (site / ".nojekyll").touch()
    without_worker(site)
    with zipfile.ZipFile(site / "demo.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in (*(CODE / f"{n}.py" for n in PURE), *(f for f in sorted((CODE / "frontend").rglob("*")) if f.is_file()), ROOT / "tools/demo.py", ROOT / "tools/demo_board.py"):
            z.write(f, f.relative_to(ROOT))
        for name in ("Europe/Oslo", "UTC"):
            z.writestr(f"tz/{name}", zone(name))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
