"""Versjonen står to steder, og nettleserne henter nye filer etter den ene."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

CODE = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"


def test_same_version_everywhere():
    manifest = json.loads((CODE / "manifest.json").read_text(encoding="utf-8"))["version"]
    assert re.search(r'^VERSION = "(.+)"', (CODE / "const.py").read_text(encoding="utf-8"), re.M).group(1) == manifest
    for name in ("CHANGELOG.md", "CHANGELOG.nb.md"):
        assert f"\n## {manifest}\n" in (CODE.parent.parent / name).read_text(encoding="utf-8")


def run_page(search, version):
    """Kjør starten av tavle.html, og gi tilbake filene den henter og adressen den ender på."""
    page = (CODE / "frontend/tavle.html").read_text(encoding="utf-8")
    first = re.search(r"<script>(.*?)</script>", page, re.S).group(1)
    rest = re.search(r"<script>(document\.write.*?)</script>", page, re.S).group(1)
    code = f"""
    var ut = '', window = globalThis, location = {{ pathname: '/tavla', search: {json.dumps(search)}, hash: '#handle' }}, adresse = location.pathname + location.search + location.hash;
    var history = {{ replaceState: function (a, b, c) {{ adresse = c; }} }}, document = {{ documentElement: {{}}, write: function (t) {{ ut += t; }} }};
    {f"window.VERSJON = '{version}';" if version else ""}
    {first}
    {rest}
    console.log(JSON.stringify([ut.match(/(?:src|href)="[^"]+"/g), adresse]));
    """
    done = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
@pytest.mark.parametrize(("search", "address"), [
    ("?auto=1&drakt=linja&v=0.8.5", "/tavla?auto=1&drakt=linja#handle"),
    ("?v=0.8.5&drakt=linja", "/tavla?drakt=linja#handle"),
    ("?v=0.8.5", "/tavla#handle"),
    ("?drakt=linja", "/tavla?drakt=linja#handle"),
])
def test_old_bookmark_gets_new_files(search, address):
    """Et bokmerke med v= fra en eldre utgave hentet gamle filer fra mellomlageret også etter en oppdatering."""
    files, ends_at = run_page(search, "9.9.9")
    assert len(files) > 15 and all(f.endswith('?v=9.9.9"') for f in files), files
    assert ends_at == address


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_page_in_the_menu_uses_the_version_in_its_address():
    """I menyen til Home Assistant er siden en vanlig fil, og versjonen står bare i adressen."""
    files, ends_at = run_page("?v=0.8.7&drakt=linja", None)
    assert all(f.endswith('?v=0.8.7"') for f in files) and "v=0.8.7" in ends_at


def test_new_look_does_not_put_the_version_in_the_address():
    core = (CODE / "frontend/tavle/kjerne.js").read_text(encoding="utf-8")
    assert "window.VERSJON ? '' : (window.UTGAVE || '').replace('?', '&')" in core
    child = (CODE / "frontend/barn.html").read_text(encoding="utf-8")
    assert not re.findall(r'src="(?:sprak|skjerm)\.js"', child)
