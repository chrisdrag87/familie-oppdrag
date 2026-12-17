# -*- coding: utf-8 -*-
"""Morgenskjerm for Isaks TV: data fra kalenderen 'Skole Isak' og varselet fra weather.hjem.

Kalles fra bff.py (GET /tv/morgen, POST /tv/morgen_done). Ingen egen tilstand utenom
'ferdig i dag' (nullstilles naar datoen skifter).
"""
import json
import urllib.parse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Oslo")
CAL = "calendar.skole_isak"
WEATHER = "weather.hjem"
SHOW_FROM = (6, 0)          # morgenskjermen kan vises fra dette klokkeslettet
VINTER = (11, 12, 1, 2, 3)  # maaneder der Isak blir kjort (glatt og snoe)
_done = {"date": None}

COND = {
    "clear-night": "klart", "cloudy": "skyet", "fog": "t\u00e5ke", "hail": "hagl",
    "lightning": "tordenv\u00e6r", "lightning-rainy": "tordenv\u00e6r og regn",
    "partlycloudy": "delvis skyet", "pouring": "kraftig regn", "rainy": "regn",
    "snowy": "sn\u00f8", "snowy-rainy": "sluddv\u00e6r", "sunny": "sol",
    "windy": "bl\u00e5sevær", "windy-variant": "bl\u00e5sevær", "exceptional": "uvanlig v\u00e6r",
}
WET = ("rainy", "pouring", "lightning-rainy", "snowy-rainy", "hail", "lightning")
SNOW = ("snowy", "snowy-rainy")


def _get(ha, path):
    try:
        code, body, _ = ha("GET", path)
        if code == 200:
            return json.loads(body.decode("utf-8"))
    except Exception:
        pass
    return None


def _events(ha, day):
    s = day.replace(hour=0, minute=0, second=0, microsecond=0)
    e = s + timedelta(days=1)
    q = urllib.parse.urlencode({"start": s.isoformat(), "end": e.isoformat()})
    return _get(ha, "/api/calendars/%s?%s" % (CAL, q)) or []


def _hhmm(v):
    try:
        return datetime.fromisoformat(v).astimezone(TZ).strftime("%H:%M")
    except Exception:
        return None


def _forecast(ha):
    """Timesvarsel for i dag: {time: (temp, nedboer, tilstand, vind m/s)}."""
    try:
        code, body, _ = ha("POST", "/api/services/weather/get_forecasts?return_response",
                           {"entity_id": WEATHER, "type": "hourly"})
        if code != 200:
            return {}
        fc = json.loads(body.decode("utf-8"))["service_response"][WEATHER]["forecast"]
    except Exception:
        return {}
    out = {}
    for f in fc:
        try:
            t = datetime.fromisoformat(f["datetime"]).astimezone(TZ)
            ws = f.get("wind_speed")
            out[t.strftime("%Y-%m-%d %H")] = (
                f.get("temperature"), f.get("precipitation") or 0, f.get("condition"),
                (float(ws) / 3.6) if ws is not None else None)  # km/t -> m/s
        except Exception:
            continue
    return out


def _clothes(tmin, wet, snow, wind):
    items = []
    if wet and not snow:
        items.append(("Regnjakke", "Det regner i dag", "jakke"))
    elif tmin is not None and tmin <= -5:
        items.append(("Tykk jakke", "Det er skikkelig kaldt", "jakke"))
    elif tmin is not None and tmin <= 8:
        items.append(("Jakke", "Det er kaldt ute", "jakke"))
    elif tmin is not None and tmin <= 14:
        items.append(("Lett jakke", "Det er litt kj\u00f8lig", "jakke"))
    else:
        items.append(("Ingen jakke", "Det er varmt nok", "sol"))
    if tmin is not None and (tmin <= 5 or (tmin <= 10 and wind is not None and wind >= 8)):
        items.append(("Lue", "Under 5 grader" if tmin <= 5 else "Det bl\u00e5ser", "lue"))
    if tmin is not None and tmin <= 3:
        items.append(("Votter", "Varme hender hele veien", "votter"))
    if tmin is not None and tmin <= -8:
        items.append(("Skjerf", "Hold halsen varm", "skjerf"))
    if snow:
        items.append(("Vintersko", "Det er sn\u00f8 ute", "sko"))
    elif wet:
        items.append(("St\u00f8vler", "Det er v\u00e5tt ute", "sko"))
    return [{"name": n, "sub": s, "icon": i} for n, s, i in items[:3]]


def morgen(ha, force=False, now=None, plus=0):
    now = now or datetime.now(TZ)
    if plus:
        now = (now + timedelta(days=plus)).replace(hour=7, minute=0)
    today = now.strftime("%Y-%m-%d")
    evs = _events(ha, now)
    school = gym = None
    free = None
    cal = []
    for e in evs:
        summ = (e.get("summary") or "").strip()
        st = e.get("start") or {}
        en = e.get("end") or {}
        up = summ.upper()
        if up.startswith("SKOLEFRI"):
            reason = summ.split("\u2013", 1)[-1].strip() if "\u2013" in summ else ""
            free = {"title": summ, "reason": (e.get("description") or reason or "").strip() or reason}
        elif up.startswith("SKOLE"):
            school = {"start": _hhmm(st.get("dateTime", "")), "end": _hhmm(en.get("dateTime", ""))}
        elif up.startswith("GYM"):
            gym = True
    if school:
        cal.append({"title": "Skole \u2013 Sjetne skole", "when": "%s\u2013%s" % (school["start"], school["end"]), "kind": "skole"})
    if gym:
        cal.append({"title": "Gym \u2013 ta med gymt\u00f8y", "when": ["Mandag", "Tirsdag", "Onsdag", "Torsdag", "Fredag", "L\u00f8rdag", "S\u00f8ndag"][now.weekday()], "kind": "gym"})
    transport = None
    if school:
        if now.month in VINTER:
            transport = "kjort"
            cal.append({"title": "Du blir kj\u00f8rt til skolen", "when": "Vinter", "kind": "bil"})
        else:
            transport = "gar"
            cal.append({"title": "Du g\u00e5r eller sykler", "when": "", "kind": "sykkel"})
    if free:
        cal.insert(0, {"title": free["title"], "when": "", "kind": "fri", "reason": free["reason"]})

    w = _get(ha, "/api/states/" + WEATHER) or {}
    wa = w.get("attributes") or {}
    cond_now = w.get("state")
    fc = _forecast(ha)

    def at(h):
        return fc.get("%s %02d" % (today, h))

    temps = {}
    for h in (8, 12, 15):
        f = at(h)
        temps[h] = None if not f or f[0] is None else int(round(f[0]))
    rng = [at(h) for h in range(8, 16)]
    rng = [f for f in rng if f]
    tvals = [f[0] for f in rng if f[0] is not None]
    tmin = min(tvals) if tvals else wa.get("temperature")
    wet = any((f[2] in WET) or (f[1] or 0) >= 0.3 for f in rng) or cond_now in WET
    snow = any(f[2] in SNOW for f in rng) or cond_now in SNOW
    winds = [f[3] for f in rng if f[3] is not None]
    wind = max(winds) if winds else None
    cond_txt = COND.get(cond_now or "", cond_now or "")
    tnow = wa.get("temperature")
    note = "Rolig v\u00e6r"
    if wind is not None and wind >= 10:
        note = "Det bl\u00e5ser mye"
    elif wind is not None and wind >= 6:
        note = "Det bl\u00e5ser litt"
    if snow:
        note = "Det kommer sn\u00f8"
    elif wet:
        note = "Det kommer regn"

    barn = _get(ha, "/api/familie_oppdrag/barn/state") or {}
    try:
        rel = [t for t in barn.get("tasks", []) if t.get("active") and (t.get("available") or t.get("pending") or t.get("done_today", 0) > 0)]
        gj = {"done": len([t for t in rel if t.get("done_today", 0) > 0 or t.get("pending")]), "total": len(rel)}
    except Exception:
        gj = None

    remember = ["Matpakke", "Drikkeflaske", "Skolesekken"]
    if gym:
        remember.insert(1, "Gymt\u00f8y (gym i dag)")

    hm = (now.hour, now.minute)
    school_start = (school or {}).get("start")
    before_school = True
    if school_start:
        sh, sm = [int(x) for x in school_start.split(":")]
        before_school = hm < (sh, sm)
    show = bool(school) and SHOW_FROM <= hm and before_school and _done["date"] != today
    if force:
        show = True
    return {
        "show": show,
        "school": bool(school),
        "free": free,
        "gym": bool(gym),
        "transport": transport,
        "calendar": cal,
        "temp_now": None if tnow is None else int(round(float(tnow))),
        "cond": cond_txt,
        "temps": {"08": temps[8], "12": temps[12], "15": temps[15]},
        "note": note,
        "clothes": _clothes(None if tmin is None else float(tmin), wet, snow, wind),
        "remember": remember,
        "gjoremal": gj,
    }


def done(ha):
    _done["date"] = datetime.now(TZ).strftime("%Y-%m-%d")
    return 200, {"ok": True}


# ---------- morgenvekking av TV-en (Wake-on-LAN over Wi-Fi) ----------
import socket
import threading
import time

TV_MAC = "7c:1c:4e:5f:c2:76"   # TV-ens Wi-Fi-adresse (wlan0)
TV_IP = "192.168.68.132"
BCAST = "192.168.68.255"
WAKE_AT = (6, 40)               # samme tid som vekkingen av Isak
WAKE_UNTIL = (8, 0)
_w = {"date": None, "started": False}


def wake_tv():
    """Sender flere runder med vekkepakker (over Wi-Fi maa det ofte flere til)."""
    pkt = b"\xff" * 6 + bytes.fromhex(TV_MAC.replace(":", "")) * 16
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        for _ in range(5):
            for ip in (BCAST, TV_IP):
                for port in (9, 7):
                    s.sendto(pkt, (ip, port))
            time.sleep(0.4)
    finally:
        s.close()


def _wake_loop(ha):
    while True:
        time.sleep(30)
        try:
            now = datetime.now(TZ)
            today = now.strftime("%Y-%m-%d")
            hm = (now.hour, now.minute)
            if _w["date"] == today or not (WAKE_AT <= hm < WAKE_UNTIL):
                continue
            s = now.replace(hour=0, minute=0, second=0, microsecond=0)
            q = urllib.parse.urlencode({"start": s.isoformat(), "end": (s + timedelta(days=1)).isoformat()})
            evs = _get(ha, "/api/calendars/%s?%s" % (CAL, q))
            if evs is None:
                continue          # kalenderen svarte ikke: proev igjen om 30 s
            _w["date"] = today
            if any((e.get("summary") or "").strip().upper().startswith("SKOLE")
                   and not (e.get("summary") or "").strip().upper().startswith("SKOLEFRI") for e in evs):
                wake_tv()
        except Exception:
            pass


def start(ha):
    if not _w["started"]:
        _w["started"] = True
        threading.Thread(target=_wake_loop, args=(ha,), daemon=True).start()
