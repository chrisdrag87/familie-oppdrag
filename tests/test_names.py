"""En egenskap som får samme navn som en metode, skriver over den. Det merkes først når metoden kalles."""
import ast
from pathlib import Path

import pytest

CODE = Path(__file__).parent.parent / "custom_components/familie_oppdrag"


@pytest.mark.parametrize("file", sorted(CODE.rglob("*.py")), ids=lambda f: f.stem)
def test_no_attribute_hides_a_method(file):
    for cls in (n for n in ast.walk(ast.parse(file.read_text("utf-8"))) if isinstance(n, ast.ClassDef)):
        names = [n.name for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.decorator_list]
        assigned = {n.attr for n in ast.walk(cls) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and getattr(n.value, "id", "") == "self"}
        assert not assigned & set(names), f"{cls.name}: {assigned & set(names)}"
        assert len(names) == len(set(names)), cls.name


def test_adult_styles_do_not_leak():
    """voksen.css lastes sist. Et navn som alt brukes i et annet stilark, må stå under en egen forelder, ellers endres andre vinduer."""
    import re
    from pathlib import Path
    folder = Path(__file__).parent.parent / "custom_components/familie_oppdrag/frontend/tavle"
    strip = lambda t: re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    others = " ".join(strip(p.read_text(encoding="utf-8")) for p in folder.glob("*.css") if p.name != "voksen.css")
    known = set(re.findall(r"\.([a-zA-Z][\w-]*)", re.sub(r"\{[^{}]*\}", " ", others)))
    selectors = [x.strip() for block in re.findall(r"([^{}]+)\{[^{}]*\}", strip((folder / "voksen.css").read_text(encoding="utf-8"))) for x in block.split(",")]
    leaks = [x for x in selectors if re.fullmatch(r"\.[\w-]+(:[\w-]+(\([^)]*\))?)*", x) and re.match(r"\.([\w-]+)", x)[1] in known]
    assert not leaks, leaks
