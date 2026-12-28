"""Hvem får se tavla uten innlogging."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "custom_components" / "familie_oppdrag"))
home = importlib.import_module("home")
URLS = ("http://ha.eksempel.no:8123", None)


def test_only_names_that_belong_at_home():
    for ok in ("10.0.0.10", "[fd00::1]", "homeassistant", "homeassistant.local", "HA.Lan", "tavla.home.arpa", "ha.eksempel.no", "homeassistant.local."):
        assert home.own_host(ok, URLS), ok
    for no in ("", None, "ond.example.com", "homeassistant.local.example.com", "eksempel.no", "10.0.0.10.nip.io"):
        assert not home.own_host(no, URLS), no


def test_a_proxy_must_tell_who_is_coming():
    assert not home.hides_sender({"Host": "x"}) and not home.hides_sender({"X-Forwarded-For": "1.2.3.4", "X-Forwarded-Proto": "https"})
    assert home.hides_sender({"CF-Ray": "1"}) and home.hides_sender({"X-Forwarded-Proto": "https"})
