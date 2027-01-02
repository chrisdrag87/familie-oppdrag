"""Historikkfilene: én hendelse på hver linje, og det nye legges til nederst. Ren Python, uten Home Assistant. Leser og skriver til disk, så det skal aldri kalles rett fra event loop."""
from __future__ import annotations

import json
import logging
import os
from typing import Any

_LOGGER = logging.getLogger(__name__)


def read(path: str) -> list[Any]:
    out: list[Any] = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:  # en halv bokstav skal heller ikke stoppe resten
            for n, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except ValueError:
                    _LOGGER.warning("Hopper over ødelagt linje %s i %s", n, os.path.basename(path))
    except FileNotFoundError:
        pass
    return out


def append(path: str, events: list[dict[str, Any]]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        for ev in events:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
