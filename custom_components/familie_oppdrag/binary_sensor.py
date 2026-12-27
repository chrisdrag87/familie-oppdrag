"""Sensorer som sier om en enhet har en godkjent skjermtidsøkt akkurat nå.

Brukes av vaktautomasjonene (f.eks. PS5): «ingen aktiv økt» betyr at enheten ikke skal være i bruk.
Sensoren er av hvis noe er uklart, slik at vakten slår til på den sikre siden.
"""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DEVICES, DOMAIN
from .manager import Manager


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    mgr: Manager = hass.data[DOMAIN]["manager"]
    async_add_entities([SessionActive(mgr, entry, dev) for dev in mgr.engine.settings["devices"]])


class SessionActive(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, mgr: Manager, entry: ConfigEntry, device: str) -> None:
        self._mgr = mgr
        self._device = device
        self._attr_unique_id = f"{entry.entry_id}_okt_{device}"
        self._attr_name = f"{DEVICES.get(device, device)} godkjent økt"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name="Familie-oppdrag")

    def _session(self) -> dict | None:
        s = self._mgr.engine.summary(self._mgr_now()).get("active_session")
        return s if s and s.get("device") == self._device else None

    @staticmethod
    def _mgr_now():
        from homeassistant.util import dt as dt_util
        return dt_util.utcnow()

    @property
    def is_on(self) -> bool:
        return self._session() is not None

    @property
    def extra_state_attributes(self) -> dict:
        s = self._session()
        return {"slutter": s.get("ends"), "minutter": s.get("minutes")} if s else {}

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._mgr.add_listener(self.async_write_ha_state))
