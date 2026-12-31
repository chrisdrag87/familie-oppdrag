import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "familie_oppdrag"))
import pin as pin_
from pin import PinGate, check_record, make_record, valid_format


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def gate(pin="1234", **kw):
    c = Clock()
    return PinGate(make_record(pin), clock=c, **kw), c


def test_format():
    assert valid_format("1234") and valid_format("12345678")
    assert not valid_format("123") and not valid_format("123456789")
    assert not valid_format("12a4") and not valid_format("") and not valid_format(1234)
    assert not valid_format("١٢٣٤")  # ikke-ASCII sifre


def test_record_hashed_and_salted():
    long = make_record("12345678")  # fire sifre kan stå i en tilfeldig hash
    a, b = make_record("1234"), make_record("1234")
    assert "12345678" not in str(long) and a["hash"] != b["hash"]
    assert check_record(a, "1234") and not check_record(a, "4321")
    assert not check_record(None, "1234") and not check_record({"salt": "x", "hash": "y"}, "1234")


def test_unlock_flow_and_per_user():
    g, _ = gate()
    assert not g.is_unlocked("u1")
    assert g.attempt("u1", "1234") == "ok"
    assert g.is_unlocked("u1") and not g.is_unlocked("u2")
    g.lock("u1")
    assert not g.is_unlocked("u1")


def test_expiry_and_touch():
    g, c = gate(unlock_seconds=600)
    g.attempt("u1", "1234")
    c.t += 500
    g.touch("u1")  # handling forlenger
    c.t += 500
    assert g.is_unlocked("u1")
    c.t += 101
    assert not g.is_unlocked("u1")
    g.touch("u1")  # låst: touch gjør ingenting
    assert not g.is_unlocked("u1")


def test_lockout_after_failures_even_with_right_pin():
    g, c = gate(max_fail=5, lock_seconds=600)
    assert [g.attempt("u1", "0000") for _ in range(4)] == ["feil"] * 4
    assert g.attempt("u1", "0000") == "last"
    assert g.attempt("u1", "1234") == "last" and not g.is_unlocked("u1")
    c.t += 601
    assert g.attempt("u1", "1234") == "ok"


def test_success_clears_failures():
    g, _ = gate(max_fail=3)
    g.attempt("u1", "0"); g.attempt("u1", "0")
    assert g.attempt("u1", "1234") == "ok"
    assert g.attempt("u2", "0") == "feil"


def test_no_pin_never_unlocked_and_reset_locks_all():
    g = PinGate()
    assert g.attempt("u1", "1234") == "ingen_pin" and not g.is_unlocked("u1")
    g, _ = gate()
    g.attempt("u1", "1234")
    g.clear()
    assert not g.has_pin and not g.is_unlocked("u1")


def test_set_record_locks_everyone():
    g, _ = gate()
    g.attempt("u1", "1234")
    g.set_record(make_record("9999"))
    assert not g.is_unlocked("u1") and g.attempt("u1", "9999") == "ok"


def test_many_at_once_do_not_get_past_the_limit():
    """Forsøket telles før PIN-en sjekkes. Ellers kunne hundre samtidige forsøk fått svar på hver sin PIN."""
    import threading
    gate = PinGate(make_record("2468"))
    real, seen, start = pin_.check_record, [], threading.Barrier(40)

    def slow(record, value):
        seen.append(value)
        return real(record, value)
    pin_.check_record = slow
    try:
        def go(n):
            start.wait()
            gate.attempt(f"x{n}", f"{n:04d}")
        threads = [threading.Thread(target=go, args=(n,)) for n in range(40)]
        [t.start() for t in threads], [t.join() for t in threads]
    finally:
        pin_.check_record = real
    assert len(seen) == 5 and gate.attempt("a", "2468") == "last"


def test_the_right_pin_clears_the_count():
    gate = PinGate(make_record("2468"))
    for _ in range(3):
        assert [gate.attempt("a", "1111") for _ in range(4)] == ["feil"] * 4 and gate.attempt("a", "2468") == "ok"
