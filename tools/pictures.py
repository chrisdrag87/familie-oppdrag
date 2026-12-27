#!/usr/bin/env python3
"""Lager bildene i docs/img og ikonet. Alt innhold er oppdiktet. Trenger Playwright og Pillow. Kjør: python3 tools/pictures.py"""
import base64
import io
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

U, OUT = "http://127.0.0.1:8098", Path("docs/img")
BRAND = Path("custom_components/familie_oppdrag/brand")
BARN, VOKSEN = "/barn/?barn=1", "/voksen/#apen"
STAR = ('<path d="M128 46l24.6 50 55.2 8-40 39 9.5 55L128 172l-49.3 26 9.5-55-40-39 55.2-8z" fill="#fbd35c" stroke="#fbd35c" stroke-width="14" stroke-linejoin="round"/>'
        '<path d="M99 128l21 21 39-41" fill="none" stroke="#1f6f5c" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>')
ICON = f'<svg viewBox="0 0 256 256" xmlns="http://www.w3.org/2000/svg"><rect width="256" height="256" rx="58" fill="#1f6f5c"/>{STAR}</svg>'
TAP = """e=>{const r=e.getBoundingClientRect(),d=document.createElement('div');d.id='tap';d.style.cssText=`position:fixed;z-index:99;pointer-events:none;
left:${r.x+r.width/2-34}px;top:${r.y+r.height/2-34}px;width:68px;height:68px;border-radius:50%;background:#fbd35caa;border:5px solid #fbd35c;box-sizing:border-box`;document.body.appendChild(d)}"""


def server():
    p = subprocess.Popen([sys.executable, "tools/demo.py", "8098"], stdout=subprocess.DEVNULL)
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    BRAND.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for name, size in (("icon.png", 256), ("icon@2x.png", 512)):
            p = b.new_page(viewport={"width": size, "height": size})
            p.set_content(f"<style>body{{margin:0;background:transparent}}svg{{display:block;width:{size}px}}</style>{ICON}")
            p.screenshot(path=str(BRAND / name), omit_background=True)
            p.close()

        s = server()
        try:
            t, f = tablet(b), phone(b, VOKSEN)
            sheet(b, "forside.png", f'''<div style="position:absolute;left:72px;top:64px;width:112px">{ICON}</div>
              <div style="position:absolute;left:72px;top:206px;width:500px"><div style="font-size:84px;font-weight:800;line-height:.98;letter-spacing:-.035em">Familie-<br>oppdrag</div>
              <p style="font-size:29px;line-height:1.42;margin:30px 0 0">Barnet gjør et oppdrag, en voksen godkjenner, og det blir skjermtid og ukepenger.</p></div>'''
                  + frame(grab(t), "left:610px;top:76px;width:830px") + frame(grab(f), "left:1290px;top:196px;width:262px", "phone"), 1600, 760)

            shots = [grab(t)]
            t.click("text=Spille")
            t.click('.dev:has-text("Switch")')
            shots.append(grab(t))
            t.click("text=Bok")
            shots.append(grab(t))
            t.click("text=Historikk")
            shots.append(grab(t))
            pos = ((40, 40), (820, 40), (40, 646), (820, 646))
            v = tablet(b, "/barn/", ".person")
            shots2 = [grab(v)]
            v.click("text=Sam")
            v.wait_for_selector(".card")
            shots2.append(grab(v))
            f2 = phone(b, VOKSEN)
            f2.click(".kid:has-text('Sam')")
            f2.wait_for_selector("h1:has-text('Sam')")
            sheet(b, "flere-barn.png", frame(shots2[0], "left:40px;top:40px;width:600px") + frame(shots2[1], "left:680px;top:40px;width:600px")
                  + frame(grab(f2), "left:1320px;top:40px;width:240px", "phone"), 1600, 580)
            sheet(b, "barnesiden.png", "".join(frame(x, f"left:{l}px;top:{y}px;width:740px") for x, (l, y) in zip(shots, pos)), 1600, 1250)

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
            t, f, frames, waits = tablet(b), phone(b, VOKSEN), [], []

            def step(text, ms, tap=None):
                if tap:
                    tap[0].locator(tap[1]).first.evaluate(TAP)
                frames.append(sheet(b, None, f'<div style="position:absolute;left:36px;top:26px;font-size:30px;font-weight:700;letter-spacing:-.01em">{text}</div>'
                                    + frame(grab(t), "left:36px;top:88px;width:640px", shadow="") + frame(grab(f), "left:716px;top:88px;width:248px", "phone", ""), 1000, 620))
                waits.append(ms)
                if tap:
                    tap[0].evaluate("document.getElementById('tap').remove()")
                    tap[0].locator(tap[1]).first.click()

            step("Alex har dekket på bordet", 1900)
            step("Alex har dekket på bordet", 900, (t, '.card:has-text("Dekke på bordet") .btn'))
            step("Alex melder fra", 1200)
            step("Alex melder fra", 900, (t, "button:has-text('Send')"))
            f.reload()
            f.wait_for_selector(".card")
            step("En voksen får beskjed", 1900)
            step("En voksen godkjenner", 1000, (f, '.card:has-text("Dekke på bordet") [data-run=approve]'))
            t.reload()
            t.wait_for_selector(".card")
            step("Ti minutter og fem kroner til Alex", 3200)
            frames = [x.quantize(255, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE) for x in frames]
            frames[0].save(OUT / "slik-virker-det.gif", save_all=True, append_images=frames[1:], duration=waits, loop=0, optimize=False)
            print("gif", (OUT / "slik-virker-det.gif").stat().st_size // 1024, "kB")
        finally:
            s.terminate()
        b.close()


if __name__ == "__main__":
    main()
