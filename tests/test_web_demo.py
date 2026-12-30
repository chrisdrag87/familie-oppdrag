"""Demoen på nettet må ha med alle filene den trenger."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "custom_components/familie_oppdrag"


def test_demo_package_has_every_module():
    pure = set(re.findall(r'"(\w+)"', re.search(r"^PURE = \((.*)\)$", (ROOT / "tools/web/build.py").read_text(encoding="utf-8"), re.M).group(1)))
    needed = {n for n in re.findall(r'"(\w+)"', (ROOT / "tools/demo.py").read_text(encoding="utf-8")) if (CODE / f"{n}.py").exists()} & pure
    demo = (ROOT / "tools/demo.py").read_text(encoding="utf-8")
    for names in re.findall(r'for n in \(([^)]*)\)', demo):
        needed |= {n for n in re.findall(r'"(\w+)"', names) if (CODE / f"{n}.py").exists()}
    needed |= set(re.findall(r'import_module\("fo\.(\w+)"\)', demo))
    todo = list(needed)
    while todo:
        text = (CODE / f"{todo.pop()}.py").read_text(encoding="utf-8")
        found = {n.strip().split(" ")[0] for line in re.findall(r"^\s*from \. import ([^\n(]+)", text, re.M) for n in line.split(",")} | set(re.findall(r"^\s*from \.(\w+) import", text, re.M))
        todo += [n for n in found - needed if (CODE / f"{n}.py").exists()]
        needed |= found
    assert not needed - pure, f"mangler i tools/web/build.py: {sorted(needed - pure)}"


def test_demo_starts_without_service_worker():
    """Nettleseren inne i Facebook har ikke service worker."""
    page = (ROOT / "tools/web/index.html").read_text(encoding="utf-8")
    assert "lett = true" in page and "window.FO_SVAR" in page
    assert "ferdig(API + sti); return;" in (CODE / "frontend/tavle/kjerne.js").read_text(encoding="utf-8")
