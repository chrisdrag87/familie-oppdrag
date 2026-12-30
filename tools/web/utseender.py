#!/usr/bin/env python3
"""Tar bildene av utseendene til demosiden på nytt:  python3 tools/web/utseender.py"""
import io
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
LOOKS = ("huset", "kjoleskapet", "fargene", "dognet", "linja")
LANGS = {"nb": [], "da": ["--sprak=da", "--land=DK", "--valuta=DKK"], "en": ["--sprak=en", "--land=GB", "--valuta=GBP"]}



def picture(page, name):
    page.wait_for_timeout(1500)
    Image.open(io.BytesIO(page.screenshot())).convert("RGB").resize((480, 360), Image.LANCZOS).save(ROOT / f"tools/web/utseender/{name}.jpg", quality=80, optimize=True)


with sync_playwright() as pw:
    page = pw.chromium.launch(channel="chromium").new_page(viewport={"width": 1024, "height": 768})
    for lang, args in LANGS.items():
        server = subprocess.Popen([sys.executable, str(ROOT / "tools/demo.py"), "8195", "--kl=16:30", "--sentral", "--begge", "--kamera", *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)
        try:
            for look in LOOKS:
                for part in ("familien", "styring", "sentral")[:3 if look == LOOKS[0] else 2]:
                    page.goto("about:blank")
                    page.goto(f"http://127.0.0.1:8195/tavle/?drakt={look}")
                    page.wait_for_selector(".til-familien")
                    page.wait_for_timeout(900)
                    box = page.locator(f".til-{part}").first.bounding_box()
                    x = {"familien": box["width"] / 2, "styring": box["width"] - 60, "sentral": 60}[part]
                    page.locator(f".til-{part}").first.click(position={"x": x, "y": box["height"] * (0.75 if part == "familien" else 0.5)})
                    picture(page, f"{lang}-{part}" if part == "sentral" else f"{lang}-{part}-{look}")
        finally:
            server.kill()
            server.wait()
