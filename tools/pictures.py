#!/usr/bin/env python3
"""Lager bildene i docs/img (norsk) og docs/img/en (engelsk), og ikonet. Alt innhold er oppdiktet. Trenger Playwright og Pillow. Kjør: python3 tools/pictures.py, eller med et språk: python3 tools/pictures.py da"""
import base64
import io
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

U, OUT = "http://127.0.0.1:8098", Path("docs/img")
LANG = "nb"
EXTRA: list[str] = []
LOOKS: dict[str, list[str]] = {}
sys.path.insert(0, "tools")
from demo_board import told_in  # noqa: E402

WORDS = {x: json.loads(Path(f"custom_components/familie_oppdrag/frontend/sprak/{x}.json").read_text("utf-8")) for x in ("en", "da")}
EXTRA_DA = {"Fotball": "Fodbold", "Familietavle, oppdrag, skjermtid og ukepenger i Home Assistant.": "Familietavle, opgaver, skærmtid og lommepenge i Home Assistant.", "Alex har dekket på bordet": "Alex har dækket bord",
            "Alex melder fra": "Alex melder fra", "En voksen får beskjed": "En voksen får besked", "En voksen godkjenner": "En voksen godkender", "Ti minutter og fem kroner til Alex": "Ti minutter og fem kroner til Alex"}
PLACE = {"nb": [], "en": ["--sprak=en", "--land=GB", "--valuta=GBP"], "da": ["--sprak=da", "--land=DK", "--valuta=DKK"]}


def W(nb, en=None):
    """Teksten på språket bildene lages på."""
    if LANG == "da":
        return EXTRA_DA.get(nb) or WORDS["da"].get(nb) or told_in("da")(nb)
    return nb if LANG == "nb" else en or WORDS["en"][nb]


ALL_LOOKS = ("huset", "kjoleskapet", "fargene", "dognet", "linja")
BRAND = Path("custom_components/familie_oppdrag/brand")
BARN, VOKSEN = "/barn/?barn=1", "/voksen/#apen"
STAR = ('<path d="M128 46l24.6 50 55.2 8-40 39 9.5 55L128 172l-49.3 26 9.5-55-40-39 55.2-8z" fill="#fbd35c" stroke="#fbd35c" stroke-width="14" stroke-linejoin="round"/>'
        '<path d="M99 128l21 21 39-41" fill="none" stroke="#1f6f5c" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>')
ICON = f'<svg viewBox="0 0 256 256" xmlns="http://www.w3.org/2000/svg"><rect width="256" height="256" rx="58" fill="#1f6f5c"/>{STAR}</svg>'
TAP = """e=>{const r=e.getBoundingClientRect(),d=document.createElement('div');d.id='tap';d.style.cssText=`position:fixed;z-index:99;pointer-events:none;
left:${r.x+r.width/2-34}px;top:${r.y+r.height/2-34}px;width:68px;height:68px;border-radius:50%;background:#fbd35caa;border:5px solid #fbd35c;box-sizing:border-box`;document.body.appendChild(d)}"""


def browser(pw):
    """Klokkeslett og datoer i feltene følger språket til nettleseren, ikke siden."""
    lang = {"nb": "nb_NO", "da": "da_DK"}.get(LANG, "en_GB")
    return pw.chromium.launch(channel="chromium", args=["--lang=" + lang.replace("_", "-")], env={**os.environ, "LANGUAGE": lang, "LANG": lang + ".UTF-8"})


def server():
    p = subprocess.Popen([sys.executable, "tools/demo.py", "8098", "--kl=15:20", *PLACE[LANG], *EXTRA, *([] if {"--sentral", "--styring"} & set(EXTRA) else ["--uten-styring"])], stdout=subprocess.DEVNULL)
    time.sleep(1.2)
    return p


def tablet(b, path=BARN, ready=".card"):
    p = b.new_page(viewport={"width": 1024, "height": 768}, device_scale_factor=1.5)
    p.goto(U + path)
    p.wait_for_selector(ready)
    return p


def phone(b, path, height=800, **k):
    p = b.new_page(viewport={"width": 390, "height": height}, device_scale_factor=2, **k)
    p.goto(U + path)
    p.wait_for_selector(".card,.pad")
    return p


def grab(p):
    p.wait_for_timeout(250)
    return "data:image/png;base64," + base64.b64encode(p.screenshot()).decode()


def frame(src, style, kind="tablet", shadow="box-shadow:0 26px 60px #0b2d2459"):
    pad, rad = (20, 34) if kind == "tablet" else (9, 40)
    return (f'<div style="position:absolute;{style};box-sizing:border-box;padding:{pad}px;background:#16211f;border-radius:{rad}px;{shadow}">'
            f'<img src="{src}" style="display:block;width:100%;border-radius:{rad - pad + 2}px"></div>')


def sheet(b, name, html, w, h, bg="#e4ede6"):
    p = b.new_page(viewport={"width": w, "height": h})
    p.set_content(f'<style>body{{margin:0;width:{w}px;height:{h}px;position:relative;overflow:hidden;background:{bg};color:#17352d;font-family:Inter,system-ui,sans-serif}}</style>{html}')
    p.wait_for_timeout(150)
    im = Image.open(io.BytesIO(p.screenshot())).convert("RGB")
    p.close()
    if name:
        im.save(OUT / name)
        print(name, (OUT / name).stat().st_size // 1024, "kB")
    return im


def board(b, look="huset", tab=None, w=1024, h=768):
    p = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1.5, locale={"nb": "nb-NO", "da": "da-DK"}.get(LANG, "en-GB"))
    p.goto(f"{U}/tavle/?drakt={look}")
    p.wait_for_selector(".faner")
    if tab:
        p.click(f".faner >> text={W(tab)}")
    return p


def board_pictures(b):
    """Familietavla: forsiden, utseendene, fanene og det foreldrene ser."""
    m = b.new_page(viewport={"width": 390, "height": 800}, device_scale_factor=2)
    m.goto(f"{U}/tavle/?drakt=huset")
    m.wait_for_selector(".busskort")
    sheet(b, "tavla.png", frame(grab(board(b)), "left:60px;top:56px;width:1130px") + frame(grab(m), "left:1230px;top:150px;width:310px", "phone"), 1600, 960)
    pos = ((30, 40), (550, 40), (1070, 40), (290, 460), (810, 460))
    shots = [grab(board(b, look)) for look in ALL_LOOKS]
    sheet(b, "tavla-utseender.png", "".join(frame(x, f"left:{l}px;top:{y}px;width:500px") for x, (l, y) in zip(shots, pos)), 1600, 880)
    pos = ((40, 40), (820, 40), (40, 646), (820, 646))
    shots = [grab(board(b, tab=t)) for t in ("Kalender", "Middag", "Handleliste")]
    p = board(b, tab="Foreldre")
    for k in "2468":
        p.click(f".taster >> text={k}")
    p.click(f".taster >> text={W('Åpne')}")
    parents = []
    for tab in ("Godkjenn", "Ferie og fri" if LANG != "en" else "Husk og beskjeder", "Buss, post og avfall"):
        section(p, tab)
        parents.append(grab(p))
    section(p, 'Familien')
    p.click(".folka >> text=Alex")
    p.locator(".ark .skoledag").first.scroll_into_view_if_needed()
    parents.append(grab(p))
    p.click(f".ark >> text={W('Avbryt')}")
    section(p, 'Bilder')
    p.click(f"text={W('Vis nå')}")
    p.wait_for_selector(".visbilde.paa")
    p.wait_for_timeout(1500)
    shots.append(grab(p))
    k = board(b, h=880)
    unlock(k)
    section(k, 'Kalendere')
    k.wait_for_timeout(200)
    sheet(b, "tavla-kalendere.png", frame(grab(k), "left:60px;top:50px;width:1080px"), 1200, 1040)
    e = board(b, tab="Kalender")
    e.locator(".liten1", has_text=W("Fotball", "Football")).last.click()
    e.wait_for_selector(".vrad")
    first = grab(e)
    e.click(".ark .rad .sterk")  # Endre
    e.wait_for_timeout(200)
    sheet(b, "tavla-avtale.png", frame(first, "left:40px;top:40px;width:740px") + frame(grab(e), "left:820px;top:40px;width:740px"), 1600, 645)
    sheet(b, "tavla-faner.png", "".join(frame(x, f"left:{l}px;top:{y}px;width:740px") for x, (l, y) in zip(shots, pos)), 1600, 1250)
    sheet(b, "tavla-foreldre.png", "".join(frame(x, f"left:{l}px;top:{y}px;width:740px") for x, (l, y) in zip(parents, pos)), 1600, 1250)


def section(p, name):
    """En del av Foreldre. Fra en annen del går veien om oversikten."""
    if name == "Kom i gang":
        p.click(f"text={W('Kom i gang på nytt')}")
        return
    if p.locator(".ftilb").count():
        p.click(".ftilb")
    p.locator(".fkort b").get_by_text(W(name), exact=True).click()


def unfold(p, name):
    """Åpner en boks som er foldet sammen."""
    p.locator(".foldtopp", has_text=W(name)).first.click()
    p.wait_for_timeout(200)


def unlock(p):
    p.click(f".faner >> text={W('Foreldre')}")
    for k in "2468":
        p.click(f".taster >> text={k}")
    p.click(f".taster >> text={W('Åpne')}")
    p.wait_for_selector(".foreldre nav, .veiviser")


def child(b, name):
    """Barnets side slik den ser ut på tavla. Gir siden og rammen inni."""
    p = board(b, tab="Oppdrag")
    p.click(f".barnkort:has-text('{name}')")
    p.wait_for_selector("iframe")
    c = p.locator("iframe").element_handle().content_frame()
    c.wait_for_selector(".card")
    return p, c


def pocket(b):
    """Foreldre på en telefon, klar til å godkjenne."""
    p = board(b, w=390, h=800)
    unlock(p)
    section(p, 'Godkjenn')
    return p


def leaving_pictures():
    """Hvem kjører, og nedtellingen til familien må gå."""
    global EXTRA
    with sync_playwright() as pw:
        b = browser(pw)
        EXTRA = ["--kl=17:27"]
        s = server()
        try:
            p = board(b)
            p.wait_for_selector(".utknapp")
            p.locator(".hend", has_text=W("Svømming", "Swimming")).first.click()
            one = grab(p)
            p.close()
            p = board(b)
            p.click(".utknapp")
            p.locator(".utting").first.click()
            sheet(b, "tavla-ut-dora.png", frame(one, "left:40px;top:40px;width:740px") + frame(grab(p), "left:820px;top:40px;width:740px"), 1600, 645)
            p.close()
            p = board(b, tab="Middag", look="huset")
            p.locator(".tallerken").first.click()
            p.wait_for_selector(".opvare")
            p.wait_for_timeout(400)
            one = grab(p)
            p.click(f".ark >> text={W('Lag maten')}")
            if LANG != "da":  # her står tiden i det første steget
                p.click(".kkbunn .neste")
            p.click(".kkur")
            p.wait_for_timeout(1100)
            sheet(b, "tavla-oppskrift.png", frame(one, "left:40px;top:40px;width:740px") + frame(grab(p), "left:820px;top:40px;width:740px"), 1600, 645)
            p.close()
            p = board(b)
            p.wait_for_selector(".klare")
            one = grab(p)
            p.click(".klare")
            q = p.frame_locator("iframe.ramme")
            if q.locator(".klarna").count() == 0:
                p.wait_for_timeout(900)
            sheet(b, "tavla-huset.png", frame(one, "left:40px;top:40px;width:740px") + frame(grab(tablet(b, "/barn/?barn=1", ".klarna")), "left:820px;top:40px;width:740px"), 1600, 645)
        finally:
            s.kill()
            s.wait()
            EXTRA = []


def look_pictures(b, dark):
    """Ett bilde per utseende: i dag og kalenderen, lyst og mørkt."""
    pos = ((40, 40), (820, 40)) if not dark else ((40, 646), (820, 646))
    for look in ALL_LOOKS:
        LOOKS.setdefault(look, []).extend(frame(grab(board(b, look, tab)), f"left:{l}px;top:{y}px;width:740px") for tab, (l, y) in zip((None, "Kalender"), pos))
        if dark:
            sheet(b, f"utseende-{look}.png", "".join(LOOKS[look]), 1600, 1250)


def page_pictures(b):
    """Barnas side og foreldresiden på telefon, i alle utseendene."""
    shots = []
    for path, ready in (("/barn/?barn=1", ".card"), (VOKSEN, ".card")):
        for look in ALL_LOOKS:
            urllib.request.urlopen(urllib.request.Request(U + "/ws/look", data=json.dumps({"look": look}).encode())).read()
            p = phone(b, path, 780)
            p.wait_for_selector(ready)
            p.wait_for_timeout(400)
            shots.append(grab(p))
            p.close()
    urllib.request.urlopen(urllib.request.Request(U + "/ws/look", data=b'{"look": "huset"}')).read()
    sheet(b, "sider-utseender.png", "".join(frame(x, f"left:{25 + i % 5 * 312}px;top:{35 + i // 5 * 620}px;width:290px", "phone") for i, x in enumerate(shots)), 1600, 1270)


def notice(rows):
    """Varsler på en telefon, tegnet. Selve varselet ser litt ulikt ut på iPhone og Android."""
    cards = "".join(f'''<div style="background:#fffffff2;border-radius:22px;padding:18px 20px;margin-top:14px;color:#16211f">
      <div style="display:flex;align-items:center;font-size:15px;color:#5b6a65"><span style="width:26px;height:26px;margin-right:9px">{ICON}</span>Familie-oppdrag<span style="margin-left:auto">{at}</span></div>
      <div style="font-size:20px;font-weight:700;margin-top:8px">{title}</div><div style="font-size:18px;line-height:1.35;margin-top:3px">{text}</div>
      {"".join(f'<div style="border-top:1px solid #0002;margin:12px -20px -6px;padding:12px 20px 6px;font-size:18px;font-weight:600;color:#1f6f5c">{x}</div>' for x in buttons)}</div>''' for at, title, text, buttons in rows)
    return f'''<div style="position:absolute;left:1190px;top:60px;width:370px;height:740px;box-sizing:border-box;padding:9px;background:#16211f;border-radius:46px;box-shadow:0 26px 60px #0b2d2459">
      <div style="height:100%;box-sizing:border-box;border-radius:38px;padding:44px 14px;background:linear-gradient(160deg,#7fb6a4,#33695a)"><div style="text-align:center;color:#fff;font-size:68px;font-weight:700;line-height:1">13:20</div>{cards}</div></div>'''


def new_pictures():
    """Reisetid i avtalen med varselet på telefonen, og barn med to hjem."""
    with sync_playwright() as pw:
        b = browser(pw)
        s = server()
        try:
            p = board(b, tab="Kalender", w=1180, h=860)
            p.locator("button", has_text=W("Ny avtale")).last.click()
            p.locator(".ark input").first.fill(W("Tannlege Alex fredag 14:30", "Dentist Alex Friday 14:30") if LANG != "da" else "Tandlæge Alex fredag 14:30")
            where = p.get_by_label(W("Hvor?"))
            where.click()
            where.press_sequentially("12 Stor" if LANG != "en" else "12 High", delay=30)
            p.wait_for_selector(".stedene button")
            p.locator(".stedene button").first.click()
            p.wait_for_selector(".ark .reise .bryter")
            p.wait_for_timeout(300)
            place = where.input_value()
            title = {"nb": "Tannlege", "da": "Tandlæge", "en": "Dentist"}[LANG]
            rows = [("13:20", {"nb": "Dra kl. 14:00", "da": "Tag af sted kl. 14:00", "en": "Leave at 14:00"}[LANG],
                     {"nb": f"{title} kl. 14:30. Ca. 21 min med bil fra der du er nå.", "da": f"{title} kl. 14:30. Ca. 21 min i bil fra, hvor du er nu.", "en": f"{title} at 14:30. About 21 min by car from where you are now."}[LANG],
                     (W("Veibeskrivelse"), W("Jeg drar nå")))]
            assert place
            sheet(b, "tavla-reise.png", frame(grab(p), "left:40px;top:40px;width:1090px") + notice(rows), 1600, 865)
            p.close()
            p = board(b, w=1180, h=860)
            unlock(p)
            section(p, 'Familien')
            unfold(p, "Når barna er her")
            p.locator(".post1:visible", has_text="Alex").first.click()
            p.click(f".ark >> text={W('Annenhver uke')}")
            p.wait_for_timeout(250)
            p.click(f".ark >> text={W('Partallsuker')}")
            p.wait_for_timeout(250)
            p.locator(".ark .valg").nth(2).locator("button").first.click()  # mandag
            p.wait_for_timeout(400)
            one = grab(p)
            p.click(f".ark >> text={W('Lukk')}")
            p.click(f".faner >> text={W('Kalender')}")
            p.wait_for_timeout(300)
            p.locator(".ukevalg button", has_text="›").click()
            p.wait_for_timeout(600)
            q = board(b)
            q.locator(".planknapp").click()
            q.wait_for_timeout(500)
            m = b.new_page(viewport={"width": 390, "height": 800}, device_scale_factor=2)
            m.goto(f"{U}/tavle/?drakt=huset")
            m.wait_for_selector(".faner")
            unlock(m)
            section(m, 'Planer')
            m.wait_for_timeout(250)
            sheet(b, "tavla-ukeplan.png", frame(grab(q), "left:40px;top:40px;width:1080px") + frame(grab(m), "left:1180px;top:40px;width:380px", "phone"), 1600, 860)
            sheet(b, "tavla-to-hjem.png", frame(one, "left:40px;top:40px;width:740px") + frame(grab(p), "left:820px;top:40px;width:740px"), 1600, 630)
        finally:
            s.kill()
            s.wait()


def to(p, who):
    """Fra Velgeren til et av dashbordene. Midt på flata kan et annet lag ligge over, så det trykkes øverst til venstre."""
    r = p.locator(f".til-{who}").first.bounding_box()
    x = r["width"] - 60 if who == "styring" else r["width"] / 2 if who == "familien" else 60
    p.locator(f".til-{who}").first.click(position={"x": x, "y": r["height"] * (0.75 if who == "familien" else 0.5)})
    p.wait_for_timeout(900)


def house_pictures():
    """Velgeren, Styring, Hjemmesentral, været, kalenderen og I morgen-kortet."""
    global EXTRA
    two = ((40, 40), (820, 40))
    pos = ((30, 40), (550, 40), (1070, 40), (290, 460), (810, 460))

    def pair(b, name, one, other):
        sheet(b, name, "".join(frame(x, f"left:{l}px;top:{y}px;width:740px") for x, (l, y) in zip((one, other), two)), 1600, 645)

    def blank(b, look="huset", **k):
        p = b.new_page(viewport={"width": 1024, "height": 768}, device_scale_factor=1.5, locale={"nb": "nb-NO", "da": "da-DK"}.get(LANG, "en-GB"))
        p.goto(f"{U}/tavle/?drakt={look}")
        p.wait_for_timeout(1300)
        return p

    with sync_playwright() as pw:
        b = browser(pw)
        EXTRA = ["--kl=19:10", "--sentral", "--begge", "--kamera"]
        s = server()
        try:
            p = blank(b)
            choose = grab(p)
            to(p, "sentral")
            home = grab(p)
            p.locator('.nav [data-id="strom"]').click()
            p.wait_for_timeout(700)
            pair(b, "hjemmesentral.png", home, grab(p))
            q = blank(b)
            to(q, "styring")
            house = grab(q)
            q.locator('[data-gjor="rom"][data-id="stue"]').last.click()
            q.wait_for_timeout(600)
            pair(b, "styring.png", house, grab(q))
            shots = []
            for look in ALL_LOOKS:
                q = blank(b, look)
                to(q, "styring")
                shots.append(grab(q))
            sheet(b, "styring-utseender.png", "".join(frame(x, f"left:{l}px;top:{y}px;width:500px") for x, (l, y) in zip(shots, pos)), 1600, 880)
        finally:
            s.kill()
            s.wait()
        EXTRA = ["--kl=19:10", "--styring"]
        s = server()
        try:
            pair(b, "velgeren.png", choose, grab(blank(b)))
        finally:
            s.kill()
            s.wait()
        EXTRA = ["--kl=16:10"]
        s = server()
        try:
            p = board(b)
            unlock(p)
            section(p, "Hjemmesentral")
            p.click(f"text={W('Sett opp')}")
            p.wait_for_timeout(700)
            one = grab(p)
            p.locator(".boks button", has_text=W("Rommene stemmer")).click()
            p.locator(".storvalg").first.click()
            p.wait_for_timeout(400)
            p.locator(".post1", has_text=W("Stue", "Living room") if LANG != "da" else "Stue").first.click()
            p.wait_for_timeout(300)
            pair(b, "hjemmesentral-oppsett.png", one, grab(p))
            w = board(b)
            w.locator(".grader").first.click()
            w.wait_for_timeout(400)
            one = grab(w)
            w.locator(".ark button", has_text=W("Time for time")).first.click()
            w.wait_for_timeout(400)
            pair(b, "tavla-vaer.png", one, grab(w))
            k = board(b, tab="Kalender")
            k.locator("button").get_by_text(W("Dag"), exact=True).first.click()
            k.wait_for_timeout(500)
            one = grab(k)
            k.locator("button").get_by_text(W("Måned"), exact=True).first.click()
            k.wait_for_timeout(700)
            pair(b, "tavla-kalender.png", one, grab(k))
        finally:
            s.kill()
            s.wait()
        EXTRA = ["--kl=18:20", "--mangler"]
        s = server()
        try:
            p = board(b)
            p.wait_for_selector(".mklar")
            one = grab(p)
            p.click(".mklar")
            p.wait_for_timeout(300)
            pair(b, "tavla-morgen.png", one, grab(p))
        finally:
            s.kill()
            s.wait()


def start_pictures():
    """Slik ser tavla ut for en familie som nettopp har begynt, og valget av kalendere."""
    with sync_playwright() as pw:
        b = browser(pw)
        s = server()
        try:
            p = board(b)
            unlock(p)
            p.wait_for_timeout(300)
            one = grab(p)
            p.click(f"text={W('Gå til oversikten')}")
            p.wait_for_timeout(300)
            sheet(b, "tavla-start.png", frame(one, "left:40px;top:40px;width:740px") + frame(grab(p), "left:820px;top:40px;width:740px"), 1600, 645)
        finally:
            s.kill()
            s.wait()


def main():
    global LANG, OUT, EXTRA
    for LANG, OUT in (("nb", Path("docs/img")), ("da", Path("docs/img/da")), ("en", Path("docs/img/en"))):
        if sys.argv[1:] and LANG not in sys.argv[1:]:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        EXTRA = ["--ny"]
        start_pictures()
        LOOKS.clear()
        for EXTRA in ([], ["--mork", "--kl=21:40"]):
            with sync_playwright() as pw:
                s = server()
                try:
                    look_pictures(browser(pw), bool(EXTRA))
                finally:
                    s.kill()
                    s.wait()
        house_pictures()
        EXTRA = []
        leaving_pictures()
        new_pictures()
        make()


def make():
    OUT.mkdir(parents=True, exist_ok=True)
    BRAND.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b = browser(pw)
        for name, size in (("icon.png", 256), ("icon@2x.png", 512)):
            p = b.new_page(viewport={"width": size, "height": size})
            p.set_content(f"<style>body{{margin:0;background:transparent}}svg{{display:block;width:{size}px}}</style>{ICON}")
            p.screenshot(path=str(BRAND / name), omit_background=True)
            p.close()

        s = server()
        try:
            page_pictures(b)
            board_pictures(b)
            m = b.new_page(viewport={"width": 390, "height": 800}, device_scale_factor=2)
            m.goto(f"{U}/tavle/?drakt=huset")
            m.wait_for_selector(".busskort")
            sheet(b, "forside.png", f'''<div style="position:absolute;left:66px;top:70px;width:100px">{ICON}</div>
              <div style="position:absolute;left:66px;top:198px;width:450px"><div style="font-size:72px;font-weight:800;line-height:.98;letter-spacing:-.035em">Familie-<br>oppdrag</div>
              <p style="font-size:28px;line-height:1.4;margin:26px 0 0">{W("Familietavle, oppdrag, skjermtid og ukepenger i Home Assistant.", "Family board, chores, screen time and pocket money in Home Assistant.")}</p></div>'''
                  + frame(grab(board(b)), "left:530px;top:60px;width:880px") + frame(grab(m), "left:1330px;top:250px;width:230px", "phone"), 1600, 780)

            t, c = child(b, "Alex")
            shots = [grab(t)]
            c.click(f"text={W('Spille')}")
            c.click('.dev:has-text("Switch")')
            shots.append(grab(t))
            for tab in ("Bok", "Historikk"):
                c.click(f"text={W(tab)}")
                shots.append(grab(t))
            pos = ((40, 40), (820, 40), (40, 646), (820, 646))
            sheet(b, "barnesiden.png", "".join(frame(x, f"left:{l}px;top:{y}px;width:740px") for x, (l, y) in zip(shots, pos)), 1600, 1250)
            f = pocket(b)
            sheet(b, "flere-barn.png", frame(grab(board(b, tab="Oppdrag")), "left:40px;top:40px;width:600px") + frame(grab(child(b, "Sam")[0]), "left:680px;top:40px;width:600px")
                  + frame(grab(f), "left:1320px;top:40px;width:240px", "phone"), 1600, 580)

            f = phone(b, VOKSEN)
            shots = [grab(phone(b, "/voksen/")), grab(f)]
            for tab in ("oppdrag", "enheter"):
                f.click(f"[data-tab={tab}]")
                shots.append(grab(f))
            sheet(b, "foreldresiden.png", "".join(frame(x, f"left:{40 + i * 390}px;top:40px;width:350px", "phone") for i, x in enumerate(shots)), 1600, 780)
        finally:
            s.terminate()
            s.wait()

        s = server()
        try:
            (t, c), f, frames, waits = child(b, "Alex"), pocket(b), [], []

            def step(text, ms, tap=None):
                if tap:
                    tap.first.evaluate(TAP)
                frames.append(sheet(b, None, f'<div style="position:absolute;left:36px;top:26px;font-size:30px;font-weight:700;letter-spacing:-.01em">{text}</div>'
                                    + frame(grab(t), "left:36px;top:88px;width:640px", shadow="") + frame(grab(f), "left:716px;top:88px;width:248px", "phone", ""), 1000, 620))
                waits.append(ms)
                if tap:
                    tap.first.evaluate("e => e.ownerDocument.getElementById('tap').remove()")
                    tap.first.click()

            step(W("Alex har dekket på bordet", "Alex has set the table"), 1900)
            step(W("Alex har dekket på bordet", "Alex has set the table"), 900, c.locator(f'.card:has-text("{W("Dekke på bordet")}") .btn'))
            step(W("Alex melder fra", "Alex reports it"), 1200)
            step(W("Alex melder fra", "Alex reports it"), 900, c.locator(f"button:has-text('{W('Ja, send')}')"))
            f.close()
            f = pocket(b)
            row = f.locator(f'.vente:has-text("{W("Dekke på bordet")}")')
            row.scroll_into_view_if_needed()
            step(W("En voksen får beskjed", "An adult is told"), 1900)
            step(W("En voksen godkjenner", "An adult approves"), 1000, row.locator(".knapp.sterk"))
            t.close()
            t, c = child(b, "Alex")
            step(W("Ti minutter og fem kroner til Alex", "Ten minutes and one pound for Alex"), 3200)
            frames = [x.quantize(255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE) for x in frames]
            frames[0].save(OUT / "slik-virker-det.gif", save_all=True, append_images=frames[1:], duration=waits, loop=0, optimize=False)
            print("gif", (OUT / "slik-virker-det.gif").stat().st_size // 1024, "kB")
        finally:
            s.terminate()
        b.close()


if __name__ == "__main__":
    main()
