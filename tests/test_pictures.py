"""Familiebildene: de krympede lagres, og lappen på Kjøleskapet venter til bildet er klart."""
import os
import shutil
import subprocess

import pytest
from test_board import ROOT, importlib

pictures = importlib.import_module("fo_board.pictures")
JS = (ROOT / "frontend/tavle/kjoleskapet.js").read_text(encoding="utf-8")


def photo(path, color, size=(3000, 2000)):
    Image = pytest.importorskip("PIL.Image")
    Image.new("RGB", size, color).save(path, "JPEG")


@pytest.fixture
def album(tmp_path):
    root = tmp_path / "familietavla"
    root.mkdir()
    photo(root / "hytta.jpg", "red")
    return root, str(tmp_path / "smabilder"), str(root / "hytta.jpg")


def stored(store):
    return sorted(os.listdir(store)) if os.path.isdir(store) else []


def prefix(root, name):
    return pictures._ident(next(p for p in pictures.files(str(root)).values() if p.endswith(name)))


def test_a_picture_is_only_shrunk_once(album, monkeypatch):
    _, store, path = album
    first = pictures.read(path, "liten", store)
    assert len(stored(store)) == 1
    monkeypatch.setattr(pictures, "shrink", lambda *a: pytest.fail("krympet to ganger"))
    assert pictures.read(path, "liten", store) == first


def test_an_empty_file_in_the_store_is_made_again(album):
    _, store, path = album
    first = pictures.read(path, "liten", store)
    open(os.path.join(store, stored(store)[0]), "wb").close()
    assert pictures.read(path, "liten", store) == first


def test_a_changed_picture_is_shrunk_again(album):
    root, store, path = album
    first = pictures.read(path, "vis", store)
    old = stored(store)
    photo(path, "blue")
    os.utime(path, ns=(1, 1))
    assert pictures.read(path, "vis", store) != first
    pictures.tidy(store, pictures.files(str(root)))
    assert len(stored(store)) == 1 and stored(store) != old


def test_a_deleted_picture_leaves_nothing_behind(album):
    root, store, path = album
    photo(root / "katten.jpg", "green")
    for file in pictures.files(str(root)).values():
        pictures.read(file, "vis", store)
        pictures.read(file, "liten", store)
    with open(os.path.join(store, "avbrutt.jpg.ny"), "wb") as f:
        f.write(b"x")
    os.remove(path)
    assert pictures.read(path, "vis", store) is None  # listen over bilder kan være et minutt gammel
    pictures.tidy(store, pictures.files(str(root)))
    assert len(stored(store)) == 2 and all(n.startswith(prefix(root, "katten.jpg")) for n in stored(store))


def test_the_least_used_go_first_when_it_is_full(album, monkeypatch):
    root, store, path = album
    photo(root / "katten.jpg", "green")
    found = pictures.files(str(root))
    for file in found.values():
        pictures.read(file, "liten", store)
    old, new = (os.path.join(store, next(n for n in stored(store) if n.startswith(prefix(root, x)))) for x in ("hytta.jpg", "katten.jpg"))
    os.utime(old, (1, 1))
    monkeypatch.setattr(pictures, "MAX_STORE", os.path.getsize(new))
    pictures.tidy(store, found)
    assert stored(store) == [os.path.basename(new)]


def test_the_picture_is_shown_even_if_it_cannot_be_stored(album, tmp_path):
    (tmp_path / "fil").write_text("x")
    assert pictures.read(album[2], "liten", str(tmp_path / "fil" / "lager"))


# En lapp uten nettleser: T.hentFil og Image svarer når prøven sier det
NOTE = """
var na = 0, Date = { now: function () { return na; } }, lapp = null, ryddet = [], hentet = [], bilder = [], svar, oversatt = 0;
var URL = { revokeObjectURL: function (u) { ryddet.push(u); } };
function Image() { bilder.push(this); }
function el(navn, a, barn) { var e = { navn: navn, kids: [], style: {}, html: '', a: a || {},
  appendChild: function (c) { e.kids.push(c); }, removeChild: function (c) { e.kids.splice(e.kids.indexOf(c), 1); },
  querySelector: function (q) { return e.kids.filter(function (c) { return c.navn === (q === 'span' ? 'span' : 'i') && (q === 'span' || !c.a['class']); })[0] || null; } };
  Object.defineProperty(e, 'innerHTML', { get: function () { return e.html; }, set: function (x) { e.html = x; } });
  (barn || []).forEach(function (c) { if (c) { e.kids.push(c); } }); return e; }
var document = { querySelector: function () { return lapp; } };
function magnet() { return el('i', { 'class': 'mag' }); }
var TEGNING = 'tegning';
var T = { h: el, call: function () { return { then: function (ok) { svar = ok; } }; }, hentFil: function (sti, ferdig) { hentet.push({ sti: sti, ferdig: ferdig }); }, hvil: function () {}, bytt: function () {} };
function tegn() { lapp = foto(T); }
function vist() { return lapp.querySelector('i').style.backgroundImage || ''; }
function tekst() { return !!lapp.querySelector('span'); }
function tegnet() { return lapp.querySelector('i').innerHTML === 'tegning'; }
function kom(n, url) { hentet[n].ferdig(url, true); }
function lastet(n, ok) { bilder[n][ok === false ? 'onerror' : 'onload'](); }
function lik(a, b, hva) { if (a !== b) { throw new Error(hva + ': ' + a + ' !== ' + b); } }
"""


def note(steps):
    top = next(x for x in JS.splitlines() if "bilde = {" in x).split("bilde = ", 1)[1].rstrip(";")
    body = JS[JS.index("  // Et av familiens egne bilder."):JS.index("  function linje(T, e, medHvem)")]
    done = subprocess.run(["node", "-e", NOTE + "var bilde = " + top + ";\n" + body + steps], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_the_drawing_stays_until_the_picture_is_ready():
    note("""
    tegn(); lik(tegnet(), true, 'tegning først'); lik(tekst(), false, 'ingen tekst før vi vet');
    svar(['a']); tegn(); lik(tekst(), false, 'familien har bilder'); lik(vist(), '', 'ikke hentet');
    kom(0, 'blob:1'); lik(vist(), '', 'hentet, men ikke lest'); lik(tegnet(), true, 'tegningen står');
    lastet(0); lik(vist(), 'url("blob:1")', 'vist'); lik(tegnet(), false, 'tegningen borte');
    """)


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_the_old_picture_stays_and_changes_after_five_minutes():
    note("""
    tegn(); svar(['a', 'b']); kom(0, 'blob:1'); lastet(0);
    na = 299999; tegn(); lik(hentet.length, 1, 'for tidlig');
    na = 300000; tegn(); svar(['a', 'b']); lik(vist(), 'url("blob:1")', 'det forrige står'); lik(ryddet.length, 0, 'ikke ryddet ennå');
    tegn(); kom(1, 'blob:2'); lastet(1); lik(vist(), 'url("blob:2")', 'nytt'); lik(ryddet.join(), 'blob:1', 'gammel adresse ryddet');
    """)


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_one_that_fails_gives_the_next_and_then_the_drawing():
    note("""
    tegn(); svar(['a', 'b', 'c', 'd']); kom(0, ''); lik(hentet.length, 2, 'neste');
    kom(1, 'blob:1'); lastet(0, false); lik(ryddet.join(), 'blob:1', 'ødelagt ryddet'); kom(2, '');
    lik(hentet.length, 3, 'høyst tre'); lik(tegnet(), true, 'tegningen'); lik(tekst(), false, 'uten tekst');
    na = 60000; tegn(); lik(typeof svar, 'function', 'prøver igjen'); svar(['a']); kom(3, 'blob:2'); lastet(1); lik(vist(), 'url("blob:2")', 'kom');
    na = 360000; tegn(); svar(['e']); kom(4, ''); lik(vist(), '', 'slettet og ingen ny'); lik(tegnet(), true, 'tegning igjen');
    """)


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_the_text_is_only_for_families_without_pictures():
    note("""
    tegn(); svar([]); lik(tekst(), true, 'heng opp'); tegn(); lik(tekst(), true, 'fortsatt');
    na = 300000; tegn(); svar(['a']); lik(tekst(), false, 'har bilder nå');
    """)


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_a_picture_that_never_answers_does_not_stop_the_note():
    note("""
    tegn(); svar(['a']);
    na = 300000; tegn(); svar(['a']); kom(1, 'blob:2'); lastet(0); lik(vist(), 'url("blob:2")', 'kom likevel');
    """)
