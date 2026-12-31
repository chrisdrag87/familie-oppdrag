"""Prøver skjermene som ikke kan logge inn: koden, nøkkelen, hva de slipper inn på, og at de kan stenges ute."""
import importlib
import re
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
pkg = types.ModuleType("fo_tablets")
pkg.__path__ = [str(ROOT)]
sys.modules["fo_tablets"] = pkg
tablets = importlib.import_module("fo_tablets.tablets")
engine = importlib.import_module("fo_tablets.engine")


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


def pair(l, p, scope="tavle", kid=None, sender="10.0.0.5"):
    j = p.begin(scope, kid, sender)
    p.approve(l, j["kode"], "Kjøkkenet", "2026-12-31")
    return p.collect(l, j["hemmelig"])


def test_a_key_only_after_an_adult_has_typed_the_code():
    l, p = [], tablets.Pairing(Clock())
    j = p.begin("tavle", None, "10.0.0.5")
    assert p.collect(l, j["hemmelig"]) is None and l == []
    with pytest.raises(engine.EngineError):
        p.collect(l, "gjetning")
    with pytest.raises(engine.EngineError):
        p.approve(l, "FEIL12", "X", "2026-12-31")
    p.approve(l, f" {j['kode'][:3].lower()} {j['kode'][3:]} ", " Kjøkkenet ", "2026-12-31")  # små bokstaver og mellomrom er greit
    assert l == []  # nøkkelen finnes ikke før skjermen henter den
    key = p.collect(l, j["hemmelig"])
    assert tablets.find(l, key)["name"] == "Kjøkkenet"
    for again in (lambda: p.collect(l, j["hemmelig"]), lambda: p.approve(l, j["kode"], "X", "2026-12-31")):
        with pytest.raises(engine.EngineError):  # både koden og hemmeligheten virker én gang
            again()


def test_only_a_digest_is_kept():
    l = []
    key = pair(l, tablets.Pairing(Clock()))
    secret = key.split(".")[1]
    assert len(secret) >= 43 and secret not in str(l) and re.fullmatch(r"[0-9a-f]{64}", l[0]["digest"])  # 256 bit
    assert "digest" not in tablets.view(l)[0]


def test_wrong_and_removed_keys():
    l, p = [], tablets.Pairing(Clock())
    a, b = pair(l, p), pair(l, p, sender="10.0.0.6")
    ident, secret = a.split(".")
    for bad in (None, "", ".", ident, ident + ".", ident + ".x", b.split(".")[0] + "." + secret, secret, a + "x", "x" * 5000, "æ.ø"):
        assert tablets.find(l, bad) is None, bad
    l = [t for t in l if t["id"] != ident]
    assert tablets.find(l, a) is None and tablets.find(l, b)


def test_codes_run_out():
    clock = Clock()
    l, p = [], tablets.Pairing(clock)
    j = p.begin("tavle", None, "10.0.0.5")
    clock.now = tablets.WAIT + 1
    with pytest.raises(engine.EngineError):
        p.approve(l, j["kode"], "X", "2026-12-31")
    with pytest.raises(engine.EngineError):
        p.collect(l, j["hemmelig"])


def test_one_waiting_from_each_address_and_a_limit():
    l, p = [], tablets.Pairing(Clock())
    first, second = p.begin("tavle", None, "10.0.0.5"), p.begin("tavle", None, "10.0.0.5")
    with pytest.raises(engine.EngineError):
        p.approve(l, first["kode"], "X", "2026-12-31")
    p.approve(l, second["kode"], "X", "2026-12-31")
    for n in range(tablets.MAX_WAITING - 1):
        p.begin("tavle", None, f"10.0.1.{n}")
    with pytest.raises(engine.EngineError):
        p.begin("tavle", None, "10.0.2.1")


def test_what_a_screen_may_open():
    board, all_kids, one = {"scope": "tavle"}, {"scope": "barn", "kid": None}, {"scope": "barn", "kid": "1"}
    assert tablets.allows(board, "tavle") and tablets.allows(board, "barn", "2")
    assert not tablets.allows(all_kids, "tavle") and tablets.allows(all_kids, "barn", "2")
    assert not tablets.allows(one, "tavle") and tablets.allows(one, "barn", "1") and not tablets.allows(one, "barn", "2") and not tablets.allows(one, "barn", None)
    l = []
    pair(l, tablets.Pairing(Clock()), scope="noe annet")
    assert l[0]["scope"] == "barn"  # det minste når det er uklart


def test_no_view_is_open_without_a_check():
    """Alt som gir noe om familien eller setter noe i gang, krever innlogging eller nøkkel. Kommer det en ny åpen adresse, må den vurderes her."""
    source = (ROOT / "api.py").read_text("utf-8")
    views = {m.group(1): m.group(0) for m in re.finditer(r"^class (\w+)\(.*?(?=^class |\Z)", source, re.S | re.M)}
    assert {n for n, body in views.items() if "requires_auth = False" in body} == {"TabletBarnView", "TabletBoardView", "ShortView", "PairView", "FeedView"}
    for name in ("TabletBarnView", "TabletBoardView"):
        for method in re.findall(r"    async def \w+\(self.*?(?=\n    async def |\n\n\n|\Z)", views[name], re.S):
            assert "tablet_of(" in method.split("return")[0] + method.split("\n")[1], method
