"""Bildene tavla viser når ingen bruker den. De ligger i mappen «familietavla» under Media i Home Assistant.

Alt her leser eller skriver filer, og skal kjøres utenfor hovedløkka.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import io
import os
import re
import secrets
from typing import Any

from .engine import EngineError

FOLDER = "familietavla"
KINDS = (".jpg", ".jpeg", ".png", ".webp")
MAX_FILES, MAX_UPLOAD, MAX_READ = 1000, 3_000_000, 40_000_000
SIZES = {"vis": 1920, "liten": 300, "rett": 1000, "plan": 2200}
MAX_STORE = 200_000_000  # plassen de ferdig krympede bildene får bruke


def _ident(name: str) -> str:
    return hashlib.sha1(name.encode(), usedforsecurity=False).hexdigest()[:16]


def files(root: str) -> dict[str, str]:
    """Bildene i mappen og i mappene under. Det som peker ut av mappen, og skjulte filer, tas ikke med."""
    out: dict[str, str] = {}
    base = os.path.realpath(root)
    for folder, folders, names in os.walk(base):
        folders[:] = sorted(f for f in folders if not f.startswith((".", "@")))
        for name in sorted(names):
            path = os.path.join(folder, name)
            if name.startswith(".") or not name.lower().endswith(KINDS) or not os.path.realpath(path).startswith(base + os.sep):
                continue
            out[_ident(os.path.relpath(path, base))] = path
            if len(out) >= MAX_FILES:
                return out
    return out


def _stored(path: str, size: str, info: os.stat_result) -> str:
    """Navnet i lageret: hvilken fil, hvilken størrelse, og når den sist ble endret."""
    return f"{_ident(path)}-{size}-{_ident(f'{info.st_mtime_ns}:{info.st_size}:{SIZES[size]}')}.jpg"


def read(path: str, size: str, store: str | None = None) -> bytes | None:
    """Bildet krympet. Med et lager krympes det bare første gang, og etter at filen er endret."""
    try:
        info = os.stat(path)
        if info.st_size > MAX_READ:
            return None
        ready = os.path.join(store, _stored(path, size, info)) if store else ""
        if ready:
            try:
                with open(ready, "rb") as f:
                    small = f.read()
                if small:  # en tom fil etter strømbrudd lages på nytt
                    os.utime(ready)  # brukt nå, så den ryddes bort sist
                    return small
            except OSError:
                pass
        with open(path, "rb") as f:
            small = shrink(f.read(), size)
    except OSError:  # slettet etter at listen ble laget
        return None
    if small and ready:
        _keep(ready, small)
    return small


def _keep(ready: str, small: bytes) -> None:
    new = f"{ready}.{secrets.token_hex(4)}.ny"
    try:
        os.makedirs(os.path.dirname(ready), exist_ok=True)
        with open(new, "wb") as f:
            f.write(small)
        os.replace(new, ready)
    except OSError:  # full disk eller skrivebeskyttet: bildet vises likevel
        try:
            os.remove(new)
        except OSError:
            pass


def tidy(store: str, found: dict[str, str]) -> None:
    """Tar bort det som ikke lenger hører til et bilde, og det som er brukt for lenge siden når det blir for mye."""
    try:
        names = os.listdir(store)
    except OSError:
        return
    current = set()
    for path in found.values():
        try:
            info = os.stat(path)
        except OSError:
            continue
        current.update(_stored(path, size, info) for size in ("vis", "liten"))
    kept = []
    for name in names:
        file = os.path.join(store, name)
        try:
            if name in current:
                info = os.stat(file)
                kept.append((info.st_mtime, info.st_size, file))
            else:
                os.remove(file)
        except OSError:
            pass
    total = sum(size for _, size, _ in kept)
    for _, size, file in sorted(kept):
        if total <= MAX_STORE:
            break
        try:
            os.remove(file)
            total -= size
        except OSError:
            pass


def shrink(raw: bytes, size: str) -> bytes | None:
    """Bildet i passende størrelse og riktig vei opp. Eldre nettbrett tåler ikke bilder rett fra et kamera."""
    try:
        from PIL import Image, ImageOps, UnidentifiedImageError
    except ImportError:  # finnes i Home Assistant, men ikke nødvendigvis overalt
        return raw if raw.startswith(b"\xff\xd8\xff") else None
    try:
        with Image.open(io.BytesIO(raw)) as img:
            if img.width * img.height > 120_000_000:
                return None
            img.draft("RGB", (SIZES[size] * 2, SIZES[size] * 2))
            img = ImageOps.exif_transpose(img)
            img.thumbnail((SIZES[size], SIZES[size]))
            out = io.BytesIO()
            img.convert("RGB").save(out, "JPEG", quality=70 if size == "liten" else 84)  # uten opplysninger om sted og kamera
            return out.getvalue()
    except (UnidentifiedImageError, OSError, ValueError):
        return None


def page(data: Any) -> bytes:
    """En side av en ukeplan, slik nettleseren tegnet den eller slik den ble tatt bilde av."""
    m = re.fullmatch(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", str(data)[: MAX_UPLOAD * 2])
    try:
        raw = base64.b64decode(m.group(1), validate=True) if m else b""
    except binascii.Error:
        raw = b""
    small = shrink(raw, "plan") if raw.startswith(b"\xff\xd8\xff") and len(raw) <= MAX_UPLOAD else None
    if small is None:
        raise EngineError("ugyldig_plan", "Klarte ikke å bruke planen. Prøv en annen fil.")
    return small


def save(root: str, data: Any) -> None:
    m = re.fullmatch(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", str(data)[: MAX_UPLOAD * 2])
    try:
        raw = base64.b64decode(m.group(1), validate=True) if m else b""
    except binascii.Error:
        raw = b""
    if not raw.startswith(b"\xff\xd8\xff") or len(raw) > MAX_UPLOAD:
        raise EngineError("ugyldig_bilde", "Klarte ikke å bruke bildet. Prøv et annet.")
    if len(files(root)) >= MAX_FILES:
        raise EngineError("fullt", f"Det er plass til {MAX_FILES} bilder.")
    try:
        os.makedirs(root, exist_ok=True)
        name = os.path.join(root, f"tavle-{secrets.token_hex(6)}.jpg")
        with open(name + ".ny", "wb") as f:
            f.write(raw)
        os.replace(name + ".ny", name)
    except OSError as err:
        raise EngineError("ikke_lagret", "Home Assistant får ikke lagret i mappen Media.") from err


def remove(root: str, ident: str) -> None:
    """Bare bilder som er lagt inn fra tavla kan slettes fra tavla. Familiens egne filer røres ikke."""
    path = files(root).get(ident)
    if path is None:
        return
    if not re.fullmatch(r"tavle-[0-9a-f]{12}\.jpg", os.path.basename(path)):
        raise EngineError("ikke_her", "Bildet er lagt inn i Media i Home Assistant, og må slettes der.")
    os.remove(path)
