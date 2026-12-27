"""Oppsett og innstillinger for Familie-oppdrag."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector, NumberSelector, NumberSelectorConfig, NumberSelectorMode, SelectOptionDict, SelectSelector,
    SelectSelectorConfig, TextSelector,
)

from .const import (
    CONF_ADULTS, CONF_AUTOMATIC, CONF_CHILD, CONF_CHILD_NOTIFY, CONF_NOTIFY, CONF_PARENTS, DEFAULT_CHILD, DEVICES, DOMAIN,
    LEGACY_AUTOMATIC, RULE_LISTS, RULE_NUMBERS, RULE_SWITCHES,
)
from .engine import DEFAULT_SETTINGS

DEVICE_SELECT = SelectSelector(SelectSelectorConfig(
    options=[SelectOptionDict(value=k, label=v) for k, v in DEVICES.items()], multiple=True))


class FamilieOppdragConfigFlow(ConfigFlow, domain=DOMAIN):
    """Én instans, ingen innloggingsopplysninger."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            devices = user_input["devices"] or list(DEVICES)
            return self.async_create_entry(title="Familie-oppdrag", data={}, options={
                CONF_CHILD: user_input[CONF_CHILD], CONF_ADULTS: user_input.get(CONF_ADULTS, ""),
                "devices": devices, "free_devices": devices, CONF_AUTOMATIC: []})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_CHILD): str,
            vol.Optional(CONF_ADULTS, default=""): str,
            vol.Required("devices", default=list(DEVICES)): DEVICE_SELECT,
        }))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> OptionsFlow:
        return FamilieOppdragOptionsFlow()


class FamilieOppdragOptionsFlow(OptionsFlow):
    """To sider: familien (navn, tilgang og varsler) og reglene."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="init", menu_options=["familie", "regler"])

    def _save(self, user_input: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(data={**self.config_entry.options, **user_input})

    async def async_step_familie(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            # Tømte felt sendes ikke inn. Uten dette ville den gamle teksten blitt stående.
            return self._save({CONF_ADULTS: "", CONF_NOTIFY: "", CONF_CHILD_NOTIFY: "", CONF_PARENTS: [], **user_input})
        users = [u for u in await self.hass.auth.async_get_users() if u.is_active and not u.system_generated]
        cur = self.config_entry.options

        def text(key: str) -> vol.Optional:
            return vol.Optional(key, description={"suggested_value": cur.get(key, "")})

        return self.async_show_form(step_id="familie", data_schema=vol.Schema({
            vol.Required(CONF_CHILD, default=cur.get(CONF_CHILD, DEFAULT_CHILD)): str,
            text(CONF_ADULTS): TextSelector(),
            vol.Optional(CONF_PARENTS, default=cur.get(CONF_PARENTS, [])): SelectSelector(SelectSelectorConfig(
                options=[SelectOptionDict(value=u.id, label=u.name or u.id) for u in users], multiple=True)),
            text(CONF_NOTIFY): TextSelector(),
            text(CONF_CHILD_NOTIFY): TextSelector(),
        }))

    async def async_step_regler(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        mgr = self.hass.data.get(DOMAIN, {}).get("manager")
        now = {**DEFAULT_SETTINGS, **(mgr.engine.settings if mgr else {}), **self.config_entry.options, **(user_input or {})}
        if user_input is not None:
            if not user_input["devices"]:
                errors["devices"] = "minst_en"
            else:
                for key in RULE_NUMBERS:
                    user_input[key] = int(user_input[key])
                for key in ("free_devices", CONF_AUTOMATIC):
                    user_input[key] = [d for d in user_input.get(key, []) if d in user_input["devices"]]
                return self._save(user_input)
        schema: dict[Any, Any] = {}
        for key, (low, high, step, unit) in RULE_NUMBERS.items():
            schema[vol.Required(key, default=now[key])] = NumberSelector(NumberSelectorConfig(
                min=low, max=high, step=step, unit_of_measurement=unit, mode=NumberSelectorMode.BOX))
        for key in RULE_SWITCHES:
            schema[vol.Required(key, default=now[key])] = BooleanSelector()
        for key in RULE_LISTS:
            schema[vol.Required(key, default=now[key])] = DEVICE_SELECT
        schema[vol.Required(CONF_AUTOMATIC, default=now.get(CONF_AUTOMATIC, LEGACY_AUTOMATIC))] = DEVICE_SELECT
        return self.async_show_form(step_id="regler", data_schema=vol.Schema(schema), errors=errors)
