"""Hører adressen i nettleseren til et hjem? Ren Python, uten Home Assistant.

Uten dette kunne en fremmed nettside latt sitt eget navn peke på Home Assistant hjemme, og lest den åpne tavla gjennom nettleseren til familien.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from ipaddress import ip_address
from urllib.parse import urlsplit

LOCAL = (".local", ".lan", ".home", ".internal", ".home.arpa", ".localdomain", ".fritz.box")
PROXY = ("X-Real-IP", "Forwarded", "X-Forwarded-Host", "X-Forwarded-Proto", "CF-Connecting-IP", "CF-Ray")


def own_host(host: str | None, urls: Iterable[str | None]) -> bool:
    """IP-adresse, navn på hjemmenettet, eller en av adressene Home Assistant selv er satt opp med."""
    host = (host or "").strip("[]").rstrip(".").casefold()
    if not host:
        return False
    try:
        return ip_address(host) is not None
    except ValueError:
        return "." not in host or host.endswith(LOCAL) or host in {urlsplit(u).hostname for u in urls if u}


def hides_sender(headers: Mapping[str, str]) -> bool:
    """En proxy som ikke forteller hvem som kommer, får alle til å se ut som de er hjemme."""
    return "X-Forwarded-For" not in headers and any(h in headers for h in PROXY)
