"""Sensorer som sier om en enhet har en godkjent skjermtidsøkt akkurat nå.

Brukes av vaktautomasjonene (f.eks. PS5): «ingen aktiv økt» betyr at enheten ikke skal være i bruk.
Sensoren er av hvis noe er uklart, slik at vakten slår til på den sikre siden.
"""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, FIRST_CHILD
from .manager import Kid, Manager


def _base(entry: ConfigEntry, kid: Kid) -> str:
    """Det første barnet beholder id-ene fra før det kunne være flere, så automasjoner virker videre."""
    return entry.entry_id if kid.key == FIRST_CHILD else f"{entry.entry_id}_{kid.key}"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    mgr: Manager = hass.data[DOMAIN]["manager"]
    wanted = {f"{_base(entry, kid)}_okt_{dev}" for kid in mgr.kids.values() for dev in kid.devices}
    registry = er.async_get(hass)
    for ent in er.async_entries_for_config_entry(registry, entry.entry_id):
        if ent.domain == "binary_sensor" and ent.unique_id not in wanted:  # skjermen er valgt bort, eller skjermtid er slått av
            registry.async_remove(ent.entity_id)
    for kid in mgr.kids.values():
        async_add_entities([SessionActive(mgr, entry, kid, dev) for dev in kid.devices], config_subentry_id=kid.subentry_id)


class SessionActive(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, mgr: Manager, entry: ConfigEntry, kid: Kid, device: str) -> None:
        self._mgr = mgr
        self._kid = kid
        self._device = device
        base = _base(entry, kid)
        self._attr_unique_id = f"{base}_okt_{device}"
        self._attr_name = mgr.tr(f"{kid.screens[device].name} godkjent økt")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, base)}, name="Familie-oppdrag" if kid.key == FIRST_CHILD else kid.name)

    def _session(self) -> dict | None:
        s = self._kid.engine.summary(dt_util.utcnow())["active_session"]
        return s if s and s["device"] == self._device else None

    @property
    def is_on(self) -> bool:
        return self._session() is not None

    @property
    def extra_state_attributes(self) -> dict:
        s = self._session()
        return {"barn": self._kid.name, **({"slutter": s["ends"], "minutter": s["minutes"]} if s else {})}

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._mgr.add_listener(self.async_write_ha_state))
