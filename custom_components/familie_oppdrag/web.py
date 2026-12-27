"""Henter en side familien selv har limt inn lenken til. Bare sider på internett: aldri noe på nettverket hjemme."""
from __future__ import annotations

import logging
from ipaddress import ip_address
from typing import Any
from urllib.parse import urljoin, urlsplit

import aiohttp
from aiohttp.abc import AbstractResolver

from homeassistant.util.ssl import get_default_context

from .engine import EngineError

_LOGGER = logging.getLogger(__name__)
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; Familie-oppdrag; +https://github.com/chrisdrag87/familie-oppdrag)", "Accept": "text/html,image/*;q=0.9,*/*;q=0.5", "Accept-Language": "nb,no;q=0.9,da;q=0.8,en;q=0.7"}


def is_public(address: str) -> bool:
    ip = ip_address(address.split("%", 1)[0])
    ip = getattr(ip, "ipv4_mapped", None) or ip
    return ip.is_global and not ip.is_multicast


class _Public(AbstractResolver):
    """Navnet slås opp én gang, og det er den adressen det kobles til. Da kan ikke et navn bytte adresse etter kontrollen."""

    def __init__(self) -> None:
        self._real = aiohttp.ThreadedResolver()

    async def resolve(self, host: str, port: int = 0, family: Any = 0) -> list[Any]:
        found = [x for x in await self._real.resolve(host, port, family) if is_public(x["host"])]
        if not found:
            raise OSError(f"{host} er ikke på internett")
        return found

    async def close(self) -> None:
        await self._real.close()


def check(url: str) -> str:
    try:
        parts = urlsplit(url)
        host, port = parts.hostname or "", parts.port
    except ValueError as err:
        raise EngineError("ugyldig_lenke", "Lenken ser ikke riktig ut.") from err
    if parts.scheme not in ("http", "https") or not host or port not in (None, 80, 443) or parts.username:
        raise EngineError("ugyldig_lenke", "Lenken ser ikke riktig ut.")
    try:
        ip_address(host)
    except ValueError:
        return url
    raise EngineError("ugyldig_lenke", "Lenken ser ikke riktig ut.")  # oppskriftssider har navn, ikke tall


async def fetch(url: str, limit: int) -> tuple[bytes, str, str]:
    """Innholdet, adressen det til slutt kom fra, og tegnsettet."""
    try:
        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(resolver=_Public(), ssl=get_default_context()), headers=HEADERS, timeout=aiohttp.ClientTimeout(total=20)) as s:
            for _ in range(6):
                async with s.get(check(url), allow_redirects=False) as r:
                    if r.status in (301, 302, 303, 307, 308) and r.headers.get("Location"):
                        url = urljoin(url, r.headers["Location"])
                        continue
                    if r.status == 404:
                        raise EngineError("finnes_ikke", "Siden finnes ikke. Sjekk lenken.")
                    r.raise_for_status()
                    raw = b""
                    async for part in r.content.iter_chunked(65536):
                        raw += part
                        if len(raw) > limit:
                            break
                    try:
                        "".encode(r.charset or "utf-8")
                        charset = r.charset or "utf-8"
                    except LookupError:
                        charset = "utf-8"
                    return raw, url, charset
    except (aiohttp.ClientError, TimeoutError, OSError, ValueError) as err:
        _LOGGER.debug("Fikk ikke hentet siden: %s", err)
        raise EngineError("ikke_kontakt", "Får ikke hentet siden. Noen sider slipper bare inn vanlige nettlesere. Kopier teksten på siden og lim den inn her i stedet.") from err
    raise EngineError("ikke_kontakt", "Får ikke hentet siden. Noen sider slipper bare inn vanlige nettlesere. Kopier teksten på siden og lim den inn her i stedet.")
