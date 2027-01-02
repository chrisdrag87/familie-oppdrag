"""Filfeltene må overleve at siden tegnes på nytt mens kameraet er åpent. Ellers kommer bildet aldri fram i gammel Safari."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag/frontend"
node = pytest.mark.skipif(not shutil.which("node"), reason="trenger node")

# En side uten nettleser: klokka, lytterne, bildet og lerretet svarer når prøven sier det
PAGE = """
var na = 0, lyttere = {}, kropp = [], vakter = [], bilder = [], ryddet = 0, tegning = 'data:image/jpeg;base64,AAAA';
Date.now = function () { return na; };
var setTimeout = function (f) { vakter.push(f); return vakter.length; }, clearTimeout = function (n) { vakter[n - 1] = null; };
function el(navn) { var e = { navn: navn, style: {}, a: {}, l: {}, files: [], setAttribute: function (k, v) { e.a[k] = v; }, blur: function () {}, appendChild: function () {},
  addEventListener: function (n, f) { e.l[n] = f; }, getContext: function () { return { drawImage: function () {} }; }, toDataURL: function () { if (tegning === null) { throw new Error('minne'); } return tegning; } }; return e; }
var document = { createElement: el, addEventListener: function (n, f) { lyttere[n] = f; }, body: { appendChild: function (e) { kropp.push(e); } } };
var window = { FOSprak: { t: function (s) { return s; } }, top: { document: { querySelector: function () { return null; } } } }; window.parent = window;
var URL = { createObjectURL: function () { return 'blob:1'; }, revokeObjectURL: function () { ryddet += 1; } };
function Image() { this.width = 4000; this.height = 3000; bilder.push(this); }
function lik(a, b, hva) { if (a !== b) { throw new Error(hva + ': ' + a + ' !== ' + b); } }
"""


def page(steps):
    code = PAGE + (FOLDER / "skjerm.js").read_text(encoding="utf-8") + "\nvar K = window.SKJERM;\n" + steps
    done = subprocess.run(["node", "-"], input=code, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr


@node
def test_the_field_is_the_same_after_a_redraw():
    page("""
    var fikk = '', f = K.filfelt('a', { accept: 'image/*' }, function () { fikk = 'gammel'; });
    f.l.click(); var g = K.filfelt('a', { accept: 'image/*' }, function (l) { fikk = l[0]; });
    lik(f, g, 'samme felt'); lik(kropp.length, 1, 'bare ett'); f.files = ['bilde']; f.l.change(); lik(fikk, 'bilde', 'den nyeste får bildet');
    """)


@node
def test_the_page_waits_while_a_picture_is_chosen():
    page("""
    var f = K.filfelt('a', {}, function () {});
    lik(K.opptatt(), false, 'før'); f.l.click(); na = 240000; lik(K.opptatt(), true, 'i kameraet'); na = 301000; lik(K.opptatt(), false, 'aldri mer enn fem minutter');
    f.l.click(); lyttere.touchstart(); lik(K.opptatt(), false, 'angret, og trykker på siden');
    f.l.click(); f.l.change(); lik(K.opptatt(), true, 'valgt, og rekker å bli sett'); na += 15001; lik(K.opptatt(), false, 'så er det vanlig igjen');
    K.hold(300000, true); lyttere.touchstart(); lik(K.opptatt(), true, 'et trykk avbryter ikke sendingen'); K.hold(0); lik(K.opptatt(), false, 'ferdig');
    """)


@node
def test_shrinking_always_answers_once():
    page("""
    var svar = []; function s(d) { svar.push(d); }
    K.krymp('f', 1920, .85, s); bilder[0].onload(); lik(svar[0], tegning, 'gikk bra'); lik(vakter[0], null, 'vakta er av');
    K.krymp('f', 1920, .85, s); bilder[1].onerror(); lik(svar[1], null, 'ikke et bilde');
    K.krymp('f', 1920, .85, s); vakter[2](); bilder[2].onload(); lik(svar[2], null, 'svarte aldri'); lik(svar.length, 3, 'bare ett svar');
    tegning = 'data:,'; K.krymp('f', 1920, .85, s); bilder[3].onload(); lik(svar[3], null, 'tomt lerret');
    tegning = null; K.krymp('f', 1920, .85, s); bilder[4].onload(); lik(svar[4], null, 'ikke nok minne'); lik(ryddet, 5, 'ryddet');
    """)


def test_no_page_makes_its_own_file_field():
    own = [f.name for f in (*FOLDER.glob("tavle/*.js"), *FOLDER.glob("*.html")) if re.search(r"type: 'file'|type=.?file", f.read_text(encoding="utf-8"))]
    assert not own, f"bruk SKJERM.filfelt: {own}"
