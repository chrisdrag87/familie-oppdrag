"""Versjonen står to steder, og nettleserne henter nye filer etter den ene."""
import json
import re
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"


def test_same_version_everywhere():
    manifest = json.loads((CODE / "manifest.json").read_text(encoding="utf-8"))["version"]
    assert re.search(r'^VERSION = "(.+)"', (CODE / "const.py").read_text(encoding="utf-8"), re.M).group(1) == manifest
    for name in ("CHANGELOG.md", "CHANGELOG.nb.md"):
        assert f"\n## {manifest}\n" in (CODE.parent.parent / name).read_text(encoding="utf-8")
