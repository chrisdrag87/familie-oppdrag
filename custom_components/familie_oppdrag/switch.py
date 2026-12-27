"""Bryteren «Voksen bruker …» for hver skjerm integrasjonen styrer. Mens den er på, stoppes ikke skjermen."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN
from .control import Screen
from .manager import Manager


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    mgr: Manager = hass.data[DOMAIN]["manager"]
    controlled = [s for s in mgr.screens.values() if s.controlled]
    wanted = {f"{entry.entry_id}_{s.key}_voksen" for s in controlled}
    registry = er.async_get(hass)
    for ent in er.async_entries_for_config_entry(registry, entry.entry_id):
        if ent.domain == "switch" and ent.unique_id not in wanted:
            registry.async_remove(ent.entity_id)
    for screen in controlled:
        async_add_entities([AdultSwitch(mgr, entry, screen)], config_subentry_id=screen.subentry_id)


class AdultSwitch(SwitchEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_icon = "mdi:account-lock-open"

    def __init__(self, mgr: Manager, entry: ConfigEntry, screen: Screen) -> None:
        self._mgr = mgr
        self._screen = screen
        self._attr_name = mgr.tr("Voksen bruker")
        self._attr_unique_id = f"{entry.entry_id}_{screen.key}_voksen"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, f"{entry.entry_id}_skjerm_{screen.key}")}, name=screen.name)

    @property
    def is_on(self) -> bool:
        return self._screen.adult

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._screen.set_adult(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._screen.set_adult(False)

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_state()) and last.state == "on":
            self._screen.adult = True
        self.async_on_remove(self._mgr.add_listener(self.async_write_ha_state))
