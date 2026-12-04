"""Oppsett og innstillinger for Familie-oppdrag."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict, SelectSelector, SelectSelectorConfig, TextSelector,
)

from .const import CONF_CHILD, CONF_CHILD_NOTIFY, CONF_NOTIFY, CONF_PARENTS, DEFAULT_CHILD, DOMAIN


class FamilieOppdragConfigFlow(ConfigFlow, domain=DOMAIN):
    """Én instans, ingen innloggingsopplysninger."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="Familie-oppdrag", data={}, options={CONF_CHILD: user_input[CONF_CHILD]})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_CHILD, default=DEFAULT_CHILD): str}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> OptionsFlow:
        return FamilieOppdragOptionsFlow()


class FamilieOppdragOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        users = [u for u in await self.hass.auth.async_get_users() if u.is_active and not u.system_generated]
        opts = [SelectOptionDict(value=u.id, label=u.name or u.id) for u in users]
        cur = self.config_entry.options
        schema = vol.Schema({
            vol.Required(CONF_CHILD, default=cur.get(CONF_CHILD, DEFAULT_CHILD)): str,
            vol.Optional(CONF_PARENTS, default=cur.get(CONF_PARENTS, [])):
                SelectSelector(SelectSelectorConfig(options=opts, multiple=True)),
            vol.Optional(CONF_NOTIFY, default=cur.get(CONF_NOTIFY, "")): TextSelector(),
            vol.Optional(CONF_CHILD_NOTIFY, default=cur.get(CONF_CHILD_NOTIFY, "")): TextSelector(),
        })
        return self.async_show_form(step_id="init", data_schema=schema)
