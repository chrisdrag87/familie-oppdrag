# -*- coding: utf-8 -*-
"""Isaks LG-TV: bytter HDMI-inngang (begrenset SSH-nokkel) og gir rommets tilstand fra Home Assistant.

Nokkelen (tv_key/tv_known_hosts) kan bare kjore 'hdmi1' eller 'hdmi2' paa TV-en
(se /home/root/bin/tv-switch.sh og authorized_keys der) - ikke generell shell-tilgang.
"""
import json
import subprocess
import threading
import time

KEY = "/etc/ipad-dash/tv_key"
KNOWN_HOSTS = "/etc/ipad-dash/tv_known_hosts"
HOST = "192.168.68.132"
ALLOWED = {"hdmi1", "hdmi2", "home"}
INPUT_DEVICE = {"hdmi1": "appletv", "hdmi2": "ps5"}

TEMP = "sensor.temperatursensor_soverom_isak_temperature"
HUM = "sensor.temperatursensor_soverom_isak_humidity"
SKJERMTID = "sensor.isak_skjermtid_igjen"
LIGHTS = {
    "taklys": "light.soverom_isak_taklys_isak",
    "sengelampe": "light.sengelampe_isak",
    "hylle": "light.soverom_isak_shelf_candles_light_from_emotion_pro",
}


def switch(input_name):
    if input_name not in ALLOWED:
        return 400, {"error": "ugyldig inngang"}
    try:
        r = subprocess.run(
            ["ssh", "-i", KEY, "-o", "UserKnownHostsFile=" + KNOWN_HOSTS,
             "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=5",
             "-o", "BatchMode=yes",
             "-o", "ControlMaster=auto", "-o", "ControlPath=/tmp/ipad-tv-%C.sock",
             "-o", "ControlPersist=600",
             "root@" + HOST, input_name],
            capture_output=True, timeout=10, text=True,
        )
    except subprocess.TimeoutExpired:
        return 504, {"error": "tidsavbrudd"}
    if r.returncode != 0:
        return 502, {"error": "tv", "detail": (r.stderr or r.stdout)[:200]}
    return 200, {"ok": True}


def _state(ha, entity):
    try:
        code, body, _ = ha("GET", "/api/states/" + entity)
        if code != 200:
            return None
        return json.loads(body.decode("utf-8")).get("state")
    except Exception:
        return None


def _num(s, nd):
    try:
        return round(float(s), nd)
    except Exception:
        return None


def _barn(ha):
    """Skjermtid og gjoremaal fra Familie-oppdrag (samme data som barnesiden)."""
    try:
        code, body, _ = ha("GET", "/api/familie_oppdrag/barn/state")
        if code == 200:
            return json.loads(body.decode("utf-8"))
    except Exception:
        pass
    return None


def state(ha):
    barn = _barn(ha)
    sk = None
    gj = None
    rem = {}
    tl = []
    if barn:
        try:
            sm = barn["summary"]
            sk = float(sm["remaining_minutes"])
            by = sm.get("remaining_by_device") or {}
            rem = {"hdmi1": int(by.get("appletv", sk)), "hdmi2": int(by.get("ps5", sk))}
        except Exception:
            sk = None
        try:
            rel = [t for t in barn.get("tasks", [])
                   if t.get("active") and (t.get("available") or t.get("pending") or t.get("done_today", 0) > 0)]
            done = len([t for t in rel if t.get("done_today", 0) > 0 or t.get("pending")])
            gj = {"done": done, "total": len(rel)}
            tl = []
            for t in rel:
                if t.get("pending"):
                    st = "venter"
                elif t.get("done_today", 0) > 0:
                    st = "ferdig"
                else:
                    st = "ledig"
                tl.append({"name": t.get("name", ""), "minutes": t.get("minutes", 0), "status": st})
        except Exception:
            gj = None
    if sk is None:
        sk = _num(_state(ha, SKJERMTID), 0)
    return {
        "temp": _num(_state(ha, TEMP), 1),
        "hum": _num(_state(ha, HUM), 0),
        "skjermtid": int(sk) if sk is not None else None,
        "gjoremal": gj,
        "remaining": rem,
        "tasks": tl,
        "lights": {k: _state(ha, v) for k, v in LIGHTS.items()},
    }


def light(ha, key):
    ent = LIGHTS.get(key)
    if not ent:
        return 400, {"error": "ugyldig lys"}
    try:
        code, _, _ = ha("POST", "/api/services/light/toggle", {"entity_id": ent})
    except Exception:
        return 502, {"error": "ha"}
    return (200, {"ok": True}) if code == 200 else (502, {"error": "ha", "code": code})


# ---------- start skjermtid fra TV-en ----------
_track = {"device": None, "t": 0.0}
_thread = {"t": None}
_lock = threading.Lock()


def _watch(ha):
    """Naar oekta er slutt (utloept eller stoppet), send TV-en tilbake til hjemskjermen."""
    while True:
        time.sleep(10)
        dev = _track["device"]
        if not dev:
            continue
        if time.time() - _track["t"] < 8:
            continue
        barn = _barn(ha)
        if not barn:
            continue
        act = (barn.get("summary") or {}).get("active_session")
        if not act or act.get("device") != dev:
            _track["device"] = None
            switch("home")


def start(ha, body):
    inp = str(body.get("input", ""))
    dev = INPUT_DEVICE.get(inp)
    try:
        minutes = int(body.get("minutes", 0))
    except Exception:
        minutes = 0
    if not dev or minutes < 1 or minutes > 600:
        return 400, {"error": "ugyldig", "message": "Ugyldig valg."}
    try:
        code, resp, _ = ha("POST", "/api/familie_oppdrag/barn/session/start", {"device": dev, "minutes": minutes})
    except Exception:
        return 502, {"error": "ha", "message": "Får ikke kontakt med systemet."}
    if code != 200:
        try:
            j = json.loads(resp.decode("utf-8"))
            return 409, {"error": j.get("code", "avvist"), "message": j.get("message", "Kan ikke starte nå.")}
        except Exception:
            return 409, {"error": "avvist", "message": "Kan ikke starte nå."}
    def _go():
        if dev == "appletv":
            try:
                ha("POST", "/api/services/remote/turn_on", {"entity_id": "remote.soverom_isak_appletv_isak"})
            except Exception:
                pass
        for _ in range(2):
            c, _r = switch(inp)
            if c == 200:
                return
            time.sleep(1)
    threading.Thread(target=_go, daemon=True).start()
    _track["device"] = dev
    _track["t"] = time.time()
    with _lock:
        if _thread["t"] is None:
            t = threading.Thread(target=_watch, args=(ha,), daemon=True)
            t.start()
            _thread["t"] = t
    return 200, {"ok": True}


def stop(ha):
    """Isak forlot HDMI-inngangen (Hjem-tasten): avslutt oekten, tiden som er igjen gaar tilbake."""
    _track["device"] = None
    try:
        code, resp, _ = ha("POST", "/api/familie_oppdrag/barn/session/stop", {})
    except Exception:
        return 502, {"error": "ha"}
    return 200, {"ok": True, "ha": code}


# ---------- telemetri fra TV-en -> HA-sensorer + 10-minutters-varsel paa skjermen ----------
_tele = {"seen": 0.0, "off_sent": True, "toast_sid": None, "wd": False}


def _put(ha, entity, state, attrs):
    try:
        ha("POST", "/api/states/" + entity, {"state": state, "attributes": attrs})
    except Exception:
        pass


def _tele_watchdog(ha):
    """Faar vi ikke noe fra TV-en paa 150 s (av/standby/frakoblet), settes TV-en til av."""
    while True:
        time.sleep(30)
        if not _tele["off_sent"] and time.time() - _tele["seen"] > 150:
            _tele["off_sent"] = True
            _put(ha, "binary_sensor.isak_tv_pa", "off", {"friendly_name": "Isak TV på", "device_class": "power"})
            _put(ha, "sensor.isak_tv_app", "frakoblet", {"friendly_name": "Isak TV app", "icon": "mdi:television-off"})


def _due_toast(ha):
    """Gir teksten som skal vises paa TV-en naar det er 10 min igjen av en okt (en gang per okt)."""
    barn = _barn(ha)
    act = ((barn or {}).get("summary") or {}).get("active_session")
    if not act or act.get("minutes", 0) <= 10 or act.get("session_id") == _tele["toast_sid"]:
        return None
    try:
        from datetime import datetime
        ends = datetime.fromisoformat(act["ends"])
        rem = (ends - datetime.now(ends.tzinfo)).total_seconds()
    except Exception:
        return None
    if 0 < rem <= 600:
        _tele["toast_sid"] = act.get("session_id")
        return "Det er 10 minutter skjermtid igjen!"
    return None


def telemetry(ha, body):
    try:
        up = float(body.get("uptime", 0))
        load = float(body.get("load", 0))
        mem = float(body.get("mem_used_pct", 0))
        temp = float(body.get("temp", 0))
    except Exception:
        return 400, {"error": "ugyldig"}
    power = str(body.get("power", ""))[:20]
    app = str(body.get("app", ""))[:60] or "ukjent"
    on = power == "Active"
    _put(ha, "binary_sensor.isak_tv_pa", "on" if on else "off", {"friendly_name": "Isak TV på", "device_class": "power"})
    _put(ha, "sensor.isak_tv_oppetid", round(up / 3600.0, 1),
         {"friendly_name": "Isak TV oppetid", "unit_of_measurement": "h", "device_class": "duration", "state_class": "measurement"})
    _put(ha, "sensor.isak_tv_minnebruk", round(mem, 0),
         {"friendly_name": "Isak TV minnebruk", "unit_of_measurement": "%", "state_class": "measurement", "icon": "mdi:memory"})
    _put(ha, "sensor.isak_tv_temperatur", round(temp, 0),
         {"friendly_name": "Isak TV temperatur", "unit_of_measurement": "°C", "device_class": "temperature", "state_class": "measurement"})
    _put(ha, "sensor.isak_tv_belastning", round(load, 1),
         {"friendly_name": "Isak TV belastning", "state_class": "measurement", "icon": "mdi:chip"})
    _put(ha, "sensor.isak_tv_app", app, {"friendly_name": "Isak TV app", "icon": "mdi:television"})
    _tele["seen"] = time.time()
    _tele["off_sent"] = False
    if not _tele["wd"]:
        _tele["wd"] = True
        threading.Thread(target=_tele_watchdog, args=(ha,), daemon=True).start()
        threading.Thread(target=_msg_watch, args=(ha,), daemon=True).start()
    res = {"ok": True}
    toast = _due_toast(ha)
    if toast:
        res["toast"] = toast
    return 200, res


# ---------- melding til Isaks TV (input_text.isak_tv_melding -> toast paa skjermen) ----------
MSG_ENTITY = "input_text.isak_tv_melding"
_TRANS = {ord("\u00e6"): "ae", ord("\u00f8"): "oe", ord("\u00e5"): "aa",
          ord("\u00c6"): "Ae", ord("\u00d8"): "Oe", ord("\u00c5"): "Aa"}


def _clean(s):
    t = s.translate(_TRANS)
    return "".join(c for c in t if c.isascii() and (c.isalnum() or c in " .,!?:-"))[:100].strip()


def _toast(msg):
    try:
        r = subprocess.run(
            ["ssh", "-i", KEY, "-o", "UserKnownHostsFile=" + KNOWN_HOSTS,
             "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=5", "-o", "BatchMode=yes",
             "root@" + HOST, "toast " + msg],
            capture_output=True, timeout=10, text=True)
        return r.returncode == 0
    except Exception:
        return False


def _msg_watch(ha):
    """Skriver noen i input_text.isak_tv_melding, vises teksten paa TV-en og feltet toemmes."""
    while True:
        time.sleep(3)
        try:
            code, body, _ = ha("GET", "/api/states/" + MSG_ENTITY)
            if code != 200:
                continue
            txt = (json.loads(body.decode("utf-8")).get("state") or "").strip()
            if txt in ("", "unknown", "unavailable"):
                continue
            clean = _clean(txt)
            if clean:
                _toast(clean)
            ha("POST", "/api/services/input_text/set_value", {"entity_id": MSG_ENTITY, "value": ""})
        except Exception:
            pass
