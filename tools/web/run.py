"""Kjører tools/demo.py inne i nettleseren (Pyodide). sw.js sender hver forespørsel fra tavla hit."""
import io
import json
import sys
import zoneinfo

zoneinfo.reset_tzpath(to=["/demo/tz"])
sys.path.insert(0, "/demo/tools")
sys.argv = ["demo.py", "--uten-dashbord", *json.loads(START_VALG)]  # noqa: F821 - settes av index.html
import demo  # noqa: E402

demo.BOARD.theme = "huset"


def fetch_school(b):
    """Nettleseren får ikke hente skoleruta selv, så demoen har sin egen."""
    if not demo.school.slug(b.get("place") or ""):
        raise demo.engine.EngineError("mangler_kommune", "Skriv hvilken kommune skolen ligger i.")
    days = (("Høstferie", "2026-10-05", "2026-10-09"), ("Juleferie", "2026-12-21", "2027-01-01"), ("Vinterferie", "2027-02-22", "2027-02-26"), ("Påskeferie", "2027-03-22", "2027-03-30"), ("Sommerferie", "2027-06-19", "2027-08-17"))
    return [{"name": n, "first": a, "last": z} for n, a, z in days]


def fetch_open(b):
    return [{"name": n, "first": a, "last": z} for n, a, z in (("Autumn break", "2026-10-26", "2026-10-30"), ("Christmas break", "2026-12-21", "2027-01-01"), ("Winter break", "2027-02-15", "2027-02-19"), ("Easter break", "2027-03-22", "2027-04-02"))]


demo.PARENT_BOARD.update({"free/fetch": fetch_school, "free/open": fetch_open, "free/regions": lambda b: []})


class Request(demo.Handler):
    """Det samme som demoserveren, uten en ekte forbindelse."""

    def __init__(self, path, headers, raw):
        self.path, self.headers, self.rfile = path, {**headers, "Content-Length": str(len(raw))}, io.BytesIO(raw)
        self.out = (404, "application/json", b"{}")

    def reply(self, body, code=200, kind="application/json"):
        self.out = (code, kind + "; charset=utf-8", body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode())


def answer(method, path, key, raw):
    r = Request(path, {"X-Tavle": key}, raw.to_py().tobytes() if raw else b"")
    try:
        r.do_POST() if method == "POST" else r.do_GET()
    except Exception as err:  # noqa: BLE001 - én feil skal ikke stoppe demoen
        print("demo:", method, path, repr(err))
        r.out = (500, "application/json", b'{"message": "Noe gikk galt i demoen."}')
    return r.out
