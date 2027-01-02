"""Eget dashbord i Styring: lista fra Home Assistant, valget, og rammen dashbordet vises i."""
import re
import shutil
import subprocess

import pytest
from test_rooms import ROOT, EngineError, rooms

JS = (ROOT / "frontend/tavle/styring.js").read_text(encoding="utf-8")


def panel(ident, kind="lovelace", title=None, admin=False):
    return {"id": ident, "kind": kind, "title": title, "admin": admin}


PANELS = [panel("config", "config", "config", True), panel("strom", title="Strøm"), panel("huset", title="Huset vårt", admin=True), panel("lovelace"), panel("home", "home", "home"), panel("familietavla", "iframe", "Familien")]
FOUND = rooms.dashboards(PANELS, "Oversikt")
OLD = {**rooms.SETTINGS, "on": True}


def choose(old=OLD, found=FOUND, **new):
    return rooms.settings(old, new, [], [], found)


def test_only_dashboards_are_listed():
    assert [(x["id"], x["name"], x["admin"]) for x in FOUND] == [("home", "Oversikt", False), ("huset", "Huset vårt", True), ("strom", "Strøm", False)]


def test_older_home_assistant_has_overview_under_lovelace():
    assert [x["id"] for x in rooms.dashboards([panel("lovelace"), panel("strom", title="Strøm")], "Oversikt")] == ["lovelace", "strom"]
    assert rooms.dashboards([panel("lovelace", title="Hjemme")], "Oversikt") == [{"id": "lovelace", "name": "Hjemme", "admin": False}]


def test_off_from_the_start_and_for_old_settings():
    assert rooms.SETTINGS["own"] is False
    assert rooms.dashboard({**rooms.SETTINGS, "on": True}, FOUND, True) is None
    assert rooms.dashboard(choose(own=True), FOUND, True) is None  # ikke valgt ennå


def test_chosen_dashboard_follows_its_name():
    c = choose(own=True, dashboard="huset")
    assert c["dashboard_name"] == "Huset vårt"
    assert rooms.dashboard(c, FOUND, True) == {"id": "huset", "name": "Huset vårt"}
    assert rooms.dashboard(c, [{"id": "huset", "name": "Nytt navn", "admin": False}], True)["name"] == "Nytt navn"


@pytest.mark.parametrize("bad", ["finnes-ikke", "config", "//evil.example", "../x", 5])
def test_only_a_listed_dashboard_can_be_chosen(bad):
    with pytest.raises(EngineError):
        choose(own=True, dashboard=bad)


def test_the_name_is_never_taken_from_the_screen():
    assert choose(own=True, dashboard="huset", dashboard_name="<b>")["dashboard_name"] == "Huset vårt"


def test_deleted_dashboard_gives_the_usual_page():
    c = choose(own=True, dashboard="huset")
    assert rooms.dashboard(c, [], True) is None
    assert rooms.dashboard(c, [], False) == {"id": "huset", "name": "Huset vårt"}  # Home Assistant starter
    later = choose(c, [], back=10)  # andre valg kan endres uten å velge dashbord på nytt
    assert (later["back"], later["dashboard"], later["dashboard_name"]) == (10, "huset", "Huset vårt")


def test_rooms_and_limits_are_kept():
    old = rooms.settings(OLD, {"hidden": ["stue"], "min": 18, "max": 24}, ["stue"], [], FOUND)
    back = rooms.settings(rooms.settings(old, {"own": True, "dashboard": "huset"}, ["stue"], [], FOUND), {"own": False}, ["stue"], [], FOUND)
    assert (back["hidden"], back["min"], back["max"], back["dashboard"]) == (["stue"], 18, 24, "huset")


def part(start, end):
    return JS[JS.index(start):JS.index(end)]


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
def test_frame_keeps_the_address_of_the_board():
    """Uten navnet bytter Home Assistant adressen til hele tavla når noen går til en annen side i dashbordet. Navnet må stå før siden lastes."""
    code = """
    var spor = [], lyttere = {}, window = { TAVLE: { rort: function () { spor.push('rort'); } } };
    function lag() { var v = {}, r = { setAttribute: function () {}, addEventListener: function (n, f) { lyttere[n] = f; }, contentWindow: { document: { addEventListener: function (n, f) { lyttere['inni ' + n] = f; } } } };
      ['name', 'src'].forEach(function (k) { Object.defineProperty(r, k, { get: function () { return v[k]; }, set: function (x) { v[k] = x; spor.push(k); } }); }); return r; }
    var document = { createElement: lag };
    """ + part("  var RAMME = ", "  function eget()") + part("  function rort()", "  function egenSide(") + """
    var r = lagRamme({ id: 'huset-vart', name: 'Huset' });
    if (r.name !== 'ha-main-window' || r.src !== '/huset-vart' || spor.join() !== 'name,src') { throw new Error(r.name + r.src + spor); }
    lyttere.load(); spor = [];
    ['touchstart', 'mousedown', 'keydown'].forEach(function (x) { lyttere['inni ' + x](); });
    if (spor.join() !== 'rort,rort,rort') { throw new Error('trykk i rammen teller ikke: ' + spor); }
    """
    done = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
@pytest.mark.parametrize("before", [None, '"auto"', '"docked"', '"always_hidden"'])
def test_the_menu_comes_back_as_it_was(before):
    code = "var l = " + ("{}" if before is None else "{ dockedSidebar: '" + before + "' }") + """, foer = JSON.stringify(l), sendt = [];
    var localStorage = { getItem: function (k) { return k in l ? l[k] : null; }, setItem: function (k, v) { l[k] = String(v); }, removeItem: function (k) { delete l[k]; } };
    function CE(n, o) { this.dock = o.detail.dock; }
    var window = { top: { CustomEvent: CE, document: { querySelector: function () { return { dispatchEvent: function (e) { sendt.push(e.dock); } }; } } } };
    """ + part("  var RAMME = ", "  function eget()") + part("  function les(k)", "  function innlogget()") + part("  function menySkjult()", "  // Et dashbord uten noe fra huset") + """
    if (meny()) { throw new Error('skal være av fra start'); }
    if (meny(true) !== true || l.dockedSidebar !== '"always_hidden"' || sendt[0] !== 'always_hidden') { throw new Error('skjult ' + JSON.stringify(l)); }
    meny(true);
    if (meny(false) !== false || JSON.stringify(l) !== foer) { throw new Error('tilbake ' + JSON.stringify(l)); }
    meny(true); l.dockedSidebar = '"docked"';  // noen viste menyen igjen i Home Assistant
    if (meny()) { throw new Error('følger ikke med'); }
    """
    done = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr


@pytest.mark.skipif(not shutil.which("node"), reason="trenger node")
@pytest.mark.parametrize("page,old,says", [
    ("silent", True, "gammel"), ("login", True, "gammel"), ("silent", False, "borte"), ("starting", True, "borte"),
    ("warning", True, "gammel"), ("accepted", True, "gammel"), ("slow warning", True, "advarsel"), ("accepted starting", True, "borte"), ("works anyway", True, ""),
    ("ready", True, ""), ("pictures", True, ""), ("elsewhere", True, ""), ("late", True, "")])
def test_the_frame_is_never_left_empty(page, old, says):
    """Gamle nettbrett henter siden til Home Assistant uten å klare å vise den. Da skal tavla si det, og ellers holde seg unna."""
    code = f"var side = '{page}', gammel = {str(old).lower()}, venter = '{says}';" + """
    var document = { createElement: function () { return gammel ? {} : { showModal: function () {} }; } };
    if (gammel) { delete Array.prototype.findLast; } else if (!('findLast' in Array.prototype)) { Array.prototype.findLast = function () {}; }
    var l = {}, localStorage = { setItem: function (k, v) { l[k] = v; }, removeItem: function (k) { delete l[k]; } }, navigator = { userAgent: 'ipad' }, egen, vist = [], tikk;
    function setInterval(f) { tikk = f; return 1; } function clearInterval() { tikk = null; }
    function el(navn, barn) { var e = { nodeType: 1, nodeName: navn, childNodes: barn || [], getBoundingClientRect: function () { return { height: 20 }; } }; e.childNodes.forEach(function (b) { b.parentNode = e; }); return e; }
    function tekst(s) { return { nodeType: 3, nodeName: '#text', nodeValue: s, childNodes: [] }; }
    function dok(s) {
      var ha = el(s === 'login' ? 'HA-AUTHORIZE' : 'HOME-ASSISTANT', s === 'ready' ? [el('DIV', [tekst('Stue')])] : s === 'pictures' ? [el('IMG')] : []), start = /silent|starting|warning|accepted/.test(s) ? el('DIV', [tekst('A project from')]) : null;
      var p = { nodeName: 'P' }, knapp = { click: function () { trykk += 1; naa = side === 'warning' ? 'accepted' : 'ready'; } }, inni = s === 'starting' ? [{ nodeName: 'HA-INIT-PAGE' }] : s === 'warning' ? [p, { nodeName: 'DIV' }] : s === 'accepted' ? [p] : s === 'accepted starting' ? [p, { nodeName: 'HA-INIT-PAGE' }] : [];
      return { body: el('BODY', [ha]), querySelector: function (q) { return /actions button/.test(q) ? (s === 'warning' ? knapp : null) : ha; }, getElementById: function (id) { return id === 'ha-launch-screen' ? start : start && { children: inni }; } };
    }
    var trykk = 0, naa = side === 'late' || side === 'slow warning' ? 'silent' : side === 'works anyway' ? 'warning' : side, r = { contentWindow: { get document() { if (naa === 'elsewhere') { throw new Error('sperret'); } return dok(naa); } } };
    """ + part("  var FORGAMMEL = ", "  function dekk(") + "function dekk(m, hva) { vist.push(hva); }" + part("  function sjekk(m)", "  function tegnEget(") + """
    var m = egen = { e: { parentNode: {} }, r: r, n: 0, sagt: '' }; pass(m);
    if (naa === 'warning') {  // sier fra med en gang, husker ingenting, og trykker ikke selv
      for (var j = 0; j < VENT + 5; j += 1) { tikk(); }
      if (m.sagt !== 'advarsel' || vist.filter(function (x) { return x === 'advarsel'; }).length !== 1 || trykk || l['fo-forgammel']) { throw new Error('advarsel ' + m.sagt + vist + trykk); }
      if (!provLikevel(m) || trykk !== 1 || (side === 'warning' && (m.sagt || vist[vist.length - 1] !== 'laster'))) { throw new Error('etter trykk ' + m.sagt + vist + trykk); }
      for (j = 0; side === 'warning' && j < VENT - 5; j += 1) { tikk(); } if (side === 'warning' && m.sagt) { throw new Error('ventet ikke'); }
    }
    for (var i = 0; i < VENT + 5 && tikk; i += 1) { tikk(); }
    if (side === 'late') { if (m.sagt !== 'gammel' || !l['fo-forgammel']) { throw new Error('sa ikke fra'); } naa = 'ready'; tikk(); }
    if (side === 'slow warning') { naa = 'warning'; tikk(); delete l['fo-forgammel']; }  // siden kom sent, men knappen skal fortsatt tilbys
    if (m.sagt !== venter || (vist[vist.length - 1] || '') !== venter) { throw new Error(m.sagt + '|' + vist); }
    if (!!l['fo-forgammel'] !== (venter === 'gammel')) { throw new Error('husker feil'); }
    """
    done = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr


def test_page_never_hands_out_a_key():
    """Skjermen logger inn selv. Tavla skal bare se om det er gjort, aldri lese eller lage en nøkkel."""
    assert re.findall(r"hassTokens[^)]*\)?", JS) == ["hassTokens')"]
    assert "!!les('hassTokens')" in JS
