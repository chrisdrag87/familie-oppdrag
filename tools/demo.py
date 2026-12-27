#!/usr/bin/env python3
"""Prøv sidene uten Home Assistant, med en oppdiktet familie.

    python3 tools/demo.py          åpne http://127.0.0.1:8099/

Bruker den ekte regelmotoren og de ekte sidene. Ingenting lagres. PIN er 2468.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent / "custom_components/familie_oppdrag"
spec = importlib.util.spec_from_file_location("engine", ROOT / "engine.py")
engine = importlib.util.module_from_spec(spec)
sys.modules["engine"] = engine
spec.loader.exec_module(engine)

OSLO = ZoneInfo("Europe/Oslo")
NOW = datetime(2026, 9, 17, 16, 20, tzinfo=OSLO)  # en vanlig torsdag
START = datetime.now(OSLO)
CHILD, ADULTS = "Alex", {"eller": "Mamma eller Pappa", "og": "Mamma og Pappa"}
NAMES = {"switch": "Nintendo Switch", "ps5": "PlayStation 5", "pc": "PC", "iphone": "iPhone", "appletv": "Apple TV"}
AUTO = ("switch", "appletv")


def now() -> datetime:
    return NOW + (datetime.now(OSLO) - START)


def build() -> engine.Engine:
    e = engine.Engine(settings={"devices": list(NAMES), "free_devices": ["appletv"]})
    monday = NOW.replace(hour=0, minute=0) - timedelta(days=NOW.weekday())
    n = 0

    def task(day: int, hour: float, tid: str, message: str = "", by: str | None = "Mamma") -> None:
        nonlocal n
        n += 1
        t = monday + timedelta(days=day, hours=hour)
        e.submit_task(t, f"demo{n}", tid, message)
        if by:
            e.approve_task(t + timedelta(minutes=9), f"demo{n}", by)

    def play(day: int, hour: float, device: str, minutes: int) -> None:
        t = monday + timedelta(days=day, hours=hour)
        e.start_session(t, device, minutes)
        e.tick(t + timedelta(minutes=minutes, seconds=5))

    for day, tasks in enumerate((
        ((7.2, "re_seng"), (15, "matboks"), (17.4, "dekke_bord"), (18.2, "tomme_oppvask")),
        ((7.1, "matpakke"), (15.1, "matboks"), (18, "rydde_bord")),
        ((7.2, "re_seng"), (7.4, "matpakke"), (17, "middag_hjelp"), (18.5, "sopla")),
    )):
        for i, (hour, tid) in enumerate(tasks):
            task(day, hour, tid, by=("Mamma", "Pappa")[(day + i) % 2])
        play(day, 19, ("switch", "ps5", "switch")[day], 30)
    t = monday + timedelta(days=2, hours=20)
    book = e.submit_book(t, "Skattejakten på Måkeøya")
    e.decide_book(t + timedelta(minutes=30), book["bid"], "Pappa", True)
    task(3, 7.2, "re_seng")
    task(3, 7.4, "matpakke", by="Pappa")
    task(3, 15.2, "tomme_oppvask", by="Mamma")
    play(3, 15.6, "appletv", 15)
    task(3, 16.1, "matboks", "Vannflaska også!", by=None)
    task(3, 16.2, "sopla", by=None)
    return e


E = build()


def snapshot(parent: bool = False) -> dict:
    t = now()
    rp = E.replay(t)
    keep = {"task_submitted", "task_approved", "task_rejected", "session_started", "session_ended", "carry_requested", "carry_approved",
            "carry_declined", "book_submitted", "book_approved", "book_declined", "payout_marked", "bonus_granted", "nullstilt"}
    out = {
        "child": CHILD, "adults": ADULTS, "now": t.isoformat(), "summary": E.summary(t), "tasks": E.task_list(t),
        "submissions": E.submissions(t)[:30], "carries": sorted(rp["carries"].values(), key=lambda c: c["ts"], reverse=True),
        "books": sorted(rp["books"].values(), key=lambda b: b["ts"], reverse=True),
        "device_info": {k: {"name": NAMES[k], "level": "automatisk" if k in AUTO else "aeresord"} for k in E.settings["devices"]},
        "settings": E.settings, "history": [x for x in reversed(E.events) if x["type"] in keep][:80]}
    if parent:
        out["all_tasks"] = list(E.tasks.values())
    return out


CHILD_CALLS = {
    "submit": lambda b: E.submit_task(now(), b["sid"], b["task_id"], b.get("message", "")),
    "session/start": lambda b: E.start_session(now(), b["device"], int(b["minutes"])),
    "session/stop": lambda b: E.stop_session(now(), "barn"),
    "carry": lambda b: E.request_carryover(now(), int(b["minutes"])),
    "book": lambda b: E.submit_book(now(), b["title"]),
}
PARENT_CALLS = {
    "approve": lambda b: E.approve_task(now(), b["sid"], "Mamma"),
    "reject": lambda b: E.reject_task(now(), b["sid"], "Mamma", b.get("reason", "")),
    "carry_decide": lambda b: E.decide_carryover(now(), b["rid"], "Mamma", b["approve"]),
    "book_decide": lambda b: E.decide_book(now(), b["bid"], "Mamma", b["approve"], b.get("override", False)),
    "bonus": lambda b: E.grant_bonus(now(), b["minutes"], b.get("reason", ""), "Mamma"),
    "payout": lambda b: E.mark_payout(now(), "Mamma"),
    "reset": lambda b: E.reset_all(now(), "Mamma"),
    "task_save": lambda b: E.upsert_task(now(), b["task"], "Mamma"),
    "task_delete": lambda b: E.delete_task(now(), b["id"], "Mamma"),
}
INDEX = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Familie-oppdrag</title>
<body style="font:20px system-ui;padding:40px"><h1>Familie-oppdrag, demo</h1><p><a href="/barn/">Barnesiden</a></p>
<p><a href="/voksen/">Foreldresiden</a> (PIN 2468)</p><p>Alt er oppdiktet, og ingenting lagres.</p>"""
PARENT = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Oppdrag</title>
<style>:root{--primary-color:#1f6f5c;--primary-background-color:#f6f3ec;--card-background-color:#fff;--primary-text-color:#1f2a37;
--secondary-text-color:#5b6472;--divider-color:#e5dfd0;--error-color:#b4402e;--paper-font-body1_-_font-family:system-ui,sans-serif}
@media(prefers-color-scheme:dark){:root{--primary-color:#4fb59b;--primary-background-color:#12181b;--card-background-color:#1c2529;
--primary-text-color:#eef2f1;--secondary-text-color:#a3b0b2;--divider-color:#2d383c}}
html,body{margin:0;height:100%;background:var(--primary-background-color)}</style><script src="/panel.js"></script><script>
var open=location.hash==="#apen",p=document.createElement("familie-oppdrag-panel");
p.hass={callWS:function(m){var t=m.type.split("/")[1];
if(t==="pin_status")return Promise.resolve({has_pin:true,unlocked:open});
if(t==="pin_lock"){open=false;return Promise.resolve({})}
if(t==="pin_unlock")return m.pin==="2468"?Promise.resolve({}):Promise.reject({message:"Feil PIN."});
return fetch("/ws/"+t,{method:"POST",body:JSON.stringify(m)}).then(function(r){return r.json().then(function(j){if(!r.ok)throw j;return j})})}};
document.addEventListener("DOMContentLoaded",function(){document.body.appendChild(p)})</script><body>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, code=200, kind="application/json"):
        data = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        pages = {"/": lambda: INDEX, "/voksen/": lambda: PARENT, "/barn/": lambda: (ROOT / "frontend/barn.html").read_bytes()}
        if path in pages:
            self.reply(pages[path](), kind="text/html")
        elif path == "/panel.js":
            self.reply((ROOT / "frontend/panel.js").read_bytes(), kind="text/javascript")
        elif path == "/api/familie_oppdrag/barn/state":
            self.reply(snapshot())
        else:
            self.reply({}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        child = self.path.startswith("/api/familie_oppdrag/barn/")
        name = self.path.split("/barn/")[1] if child else self.path[4:]
        try:
            if child:
                CHILD_CALLS[name](body)
            elif name != "state":
                PARENT_CALLS[name](body)
            self.reply(snapshot(parent=not child))
        except engine.EngineError as err:
            self.reply({"code": err.code, "message": err.message}, 400)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
    print(f"Åpne http://127.0.0.1:{port}/  (Ctrl+C stopper)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
