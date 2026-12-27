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
