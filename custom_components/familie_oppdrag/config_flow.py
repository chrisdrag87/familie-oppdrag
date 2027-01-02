"""Oppsett og innstillinger for Familie-oppdrag. Familien ligger i valgene, og hvert barn er en underoppføring."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry, ConfigFlow, ConfigFlowResult, ConfigSubentryData, ConfigSubentryFlow, OptionsFlow, SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.selector import (
    BooleanSelector, DeviceFilterSelectorConfig, DeviceSelector, DeviceSelectorConfig, EntitySelector, EntitySelectorConfig, NumberSelector, NumberSelectorConfig,
    NumberSelectorMode, QrCodeSelector, QrCodeSelectorConfig, QrErrorCorrectionLevel, SelectOptionDict, SelectSelector, SelectSelectorConfig, SelectSelectorMode, TextSelector, TimeSelector,
)
from homeassistant.util import dt as dt_util

from .const import (
    AUTO, CONF_LANGUAGE, CONF_ADULTS, CONF_BOARD, CONF_CALENDARS, CONF_CHILD, CONF_CHILD_NOTIFY, CONF_CHILDREN, CONF_DEVICE, CONF_DINNER_TIME, CONF_FREE, CONF_GUARD, CONF_KIND, CONF_MEALIE, CONF_NAME, CONF_NOTIFY,
    CONF_OWN, CONF_PARENTS, CONF_PRIVATE, CONF_REVERSE, CONF_SCREEN_TIME, CONF_SHOPPING, CONF_STOP, CONF_WAKE, CONF_WASTE, CONF_WASTE_SENSORS, CONF_WEATHER, DOMAIN, FIRST_CHILD, KIND_INTEGRATIONS, KINDS,
    MONEY_NUMBERS, MONEY_SWITCHES, NINTENDO, OTHER, STOP_DOMAINS, SUBENTRY_CHILD, SUBENTRY_SCREEN, TIME_NUMBERS, TIME_SWITCHES,
)
from .control import device_complete, device_entities, suggested_device
from .engine import DEFAULT_SETTINGS, EngineError
from .language import NORWEGIAN, available, start_amounts
from .manager import _services
from .mealie import DOMAIN as MEALIE

DOCS = "https://github.com/chrisdrag87/familie-oppdrag/blob/main/docs/"
KIND_OPTIONS = [SelectOptionDict(value=k, label={"Mobil eller nettbrett": "Mobil eller nettbrett / Phone or tablet", "Annet": "Annet / Other"}.get(v, v)) for k, v in KINDS.items()]


def _phones(hass: Any, now: Any) -> SelectSelector:
    """Telefonene som har Home Assistant-appen. Andre varseltjenester kan skrives inn."""
    options = [SelectOptionDict(value=n, label=n.removeprefix("mobile_app_").replace("_", " ").capitalize())
               for n in sorted(hass.services.async_services_for_domain("notify")) if n.startswith("mobile_app_")]
    options += [SelectOptionDict(value=n, label=n) for n in _services(now) if n not in {o["value"] for o in options}]
    return SelectSelector(SelectSelectorConfig(options=options, multiple=True, custom_value=True, mode=SelectSelectorMode.DROPDOWN))


def _rule_fields(now: dict[str, Any], numbers: dict, switches: tuple, currency: str = "NOK") -> dict[Any, Any]:
    fields: dict[Any, Any] = {}
    for key, (low, high, step, unit) in numbers.items():
        fields[vol.Required(key, default=now[key])] = NumberSelector(NumberSelectorConfig(
            min=low, max=high, step=step, unit_of_measurement=currency if unit == "kr" and currency not in ("NOK", "SEK", "DKK", "ISK") else unit, mode=NumberSelectorMode.BOX))
    for key in switches:
        fields[vol.Required(key, default=now[key])] = BooleanSelector()
    return fields


class FamilieOppdragConfigFlow(ConfigFlow, domain=DOMAIN):
    """Én familie, det første barnet og skjermene. Resten legges til etterpå."""

    VERSION = 2

    def __init__(self) -> None:
        self._input: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._input = user_input
            if user_input[CONF_SCREEN_TIME]:
                return await self.async_step_enheter()
            return self._create({CONF_SCREEN_TIME: False})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_CHILD): str,
            vol.Optional(CONF_ADULTS): str,
            vol.Required(CONF_SCREEN_TIME, default=True): BooleanSelector(),
        }))

    async def async_step_enheter(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            if user_input["kinds"]:
                return self._create({CONF_SCREEN_TIME: True}, user_input["kinds"])
            errors["kinds"] = "minst_en"
        return self.async_show_form(step_id="enheter", errors=errors, data_schema=vol.Schema({
            vol.Required("kinds"): SelectSelector(SelectSelectorConfig(
                options=[o for o in KIND_OPTIONS if o["value"] != OTHER], multiple=True, mode=SelectSelectorMode.LIST))}))

    def _create(self, child: dict[str, Any], kinds: list[str] | None = None) -> ConfigFlowResult:
        name = self._input[CONF_CHILD].strip()
        screens = [ConfigSubentryData(
            data={CONF_NAME: KINDS[k], CONF_KIND: k, CONF_FREE: True}, subentry_type=SUBENTRY_SCREEN, title=KINDS[k], unique_id=None,
        ) for k in kinds or []]
        return self.async_create_entry(
            title="Familie-oppdrag", data={}, options={CONF_ADULTS: self._input.get(CONF_ADULTS, ""), CONF_BOARD: True, CONF_LANGUAGE: AUTO},
            subentries=[ConfigSubentryData(
                data={CONF_CHILD: name, **start_amounts(self.hass.config.currency), **child}, subentry_type=SUBENTRY_CHILD, title=name, unique_id=FIRST_CHILD), *screens])

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return FamilieOppdragOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        return {SUBENTRY_CHILD: ChildFlow, SUBENTRY_SCREEN: ScreenFlow}


class FamilieOppdragOptionsFlow(OptionsFlow):
    """Det som er felles for familien: navn på de voksne, tilgang, varsler og familietavla."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="init", menu_options=["familien", "tavla", "adressen"])

    async def async_step_familien(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            # Tømte felt sendes ikke inn. Uten dette ville den gamle teksten blitt stående.
            return self.async_create_entry(data={**self.config_entry.options, CONF_ADULTS: "", CONF_NOTIFY: [], CONF_PARENTS: [], **user_input})
        languages = await self.hass.async_add_executor_job(available)
        users = [u for u in await self.hass.auth.async_get_users() if u.is_active and not u.system_generated]
        cur = self.config_entry.options

        def text(key: str) -> vol.Optional:
            return vol.Optional(key, description={"suggested_value": cur.get(key, "")})

        return self.async_show_form(step_id="familien", data_schema=vol.Schema({
            text(CONF_ADULTS): TextSelector(),
            vol.Required(CONF_LANGUAGE, default=cur.get(CONF_LANGUAGE, NORWEGIAN)): SelectSelector(SelectSelectorConfig(options=[
                SelectOptionDict(value=AUTO, label="Auto (Home Assistant)"), *(SelectOptionDict(value=k, label=v) for k, v in languages.items())], mode=SelectSelectorMode.DROPDOWN)),
            vol.Optional(CONF_PARENTS, default=cur.get(CONF_PARENTS, [])): SelectSelector(SelectSelectorConfig(
                options=[SelectOptionDict(value=u.id, label=u.name or u.id) for u in users], multiple=True)),
            vol.Optional(CONF_NOTIFY, default=_services(cur.get(CONF_NOTIFY))): _phones(self.hass, cur.get(CONF_NOTIFY)),
        }))

    async def async_step_tavla(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        empty = {CONF_CALENDARS: [], CONF_PRIVATE: [], CONF_WASTE: [], CONF_WASTE_SENSORS: [], CONF_WEATHER: None, CONF_SHOPPING: None, CONF_MEALIE: None}
        if user_input is not None:
            return self.async_create_entry(data={**self.config_entry.options, **empty, **user_input})
        cur = self.config_entry.options

        def pick(key: str, domain: str | list[str], multiple: bool = False) -> dict[Any, Any]:
            return {vol.Optional(key, description={"suggested_value": cur.get(key)}): EntitySelector(EntitySelectorConfig(domain=domain, multiple=multiple))}

        meals = self._mealie()
        source = {vol.Optional(CONF_MEALIE, description={"suggested_value": cur.get(CONF_MEALIE) if any(x["value"] == cur.get(CONF_MEALIE) for x in meals) else None}):
                  SelectSelector(SelectSelectorConfig(options=meals, mode=SelectSelectorMode.DROPDOWN))} if meals else {}
        return self.async_show_form(step_id="tavla", data_schema=vol.Schema({
            vol.Required(CONF_BOARD, default=cur.get(CONF_BOARD, False)): BooleanSelector(),
            **pick(CONF_CALENDARS, "calendar", True), **pick(CONF_PRIVATE, "calendar", True), **pick(CONF_WASTE, "calendar", True),
            **pick(CONF_WASTE_SENSORS, ["sensor", "date", "datetime", "input_datetime"], True),
            **pick(CONF_WEATHER, "weather"), **pick(CONF_SHOPPING, "todo"),
            vol.Required(CONF_DINNER_TIME, default=cur.get(CONF_DINNER_TIME, "17:00:00")): TimeSelector(), **source,
        }))

    def _mealie(self) -> list[SelectOptionDict]:
        """Oppsettene i Mealie-integrasjonen. Heter flere det samme, får de med adressen."""
        found = self.hass.config_entries.async_entries(MEALIE, include_ignore=False)
        titles = [e.title for e in found]
        return [SelectOptionDict(value=e.entry_id, label=e.title if titles.count(e.title) == 1 else f"{e.title} ({e.data.get('host')})") for e in found]

    async def async_step_adressen(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Koble til en skjerm: adressen som tekst og QR-kode, og koden skjermen viser. Bare administratorer kommer hit."""
        errors: dict[str, str] = {}
        if user_input is not None:
            hub = self.hass.data.get(DOMAIN, {}).get("hub")
            if not (user_input.get("kode") or "").strip() or hub is None:
                return await self.async_step_init()
            try:
                hub.pairing.approve(hub.board.tablets, user_input["kode"], user_input.get("navn"), dt_util.now().date().isoformat())
                return self.async_create_entry(data=dict(self.config_entry.options))
            except EngineError:
                errors["kode"] = "feil_kode"
        try:
            url = get_url(self.hass, allow_external=False, allow_cloud=False) + "/tavla"
        except NoURLAvailableError:
            return self.async_abort(reason="ingen_adresse")
        if not self.config_entry.options.get(CONF_BOARD, False):
            return self.async_abort(reason="tavla_av")
        return self.async_show_form(step_id="adressen", errors=errors, description_placeholders={"adresse": url}, data_schema=vol.Schema({
            vol.Optional("qr"): QrCodeSelector(QrCodeSelectorConfig(data=url, scale=6, error_correction_level=QrErrorCorrectionLevel.QUARTILE)),
            vol.Optional("kode", description={"suggested_value": (user_input or {}).get("kode")}): str,
            vol.Optional("navn", description={"suggested_value": (user_input or {}).get("navn")}): str}))


class ChildFlow(ConfigSubentryFlow):
    """Legg til et barn, eller endre ett som finnes."""

    def _name_taken(self, name: str, own_id: str | None = None) -> bool:
        return any(s.title.casefold() == name.casefold() for s in self._get_entry().subentries.values()
                   if s.subentry_type == SUBENTRY_CHILD and s.subentry_id != own_id)

    def _child_form(self, step: str, cur: dict[str, Any], errors: dict[str, str]) -> SubentryFlowResult:
        return self.async_show_form(step_id=step, errors=errors, data_schema=vol.Schema({
            vol.Required(CONF_CHILD, description={"suggested_value": cur.get(CONF_CHILD, "")}): str,
            vol.Required(CONF_SCREEN_TIME, default=cur.get(CONF_SCREEN_TIME, True)): BooleanSelector(),
            vol.Optional(CONF_CHILD_NOTIFY, default=_services(cur.get(CONF_CHILD_NOTIFY))): _phones(self.hass, cur.get(CONF_CHILD_NOTIFY)),
        }))

    # ---------- nytt barn ----------
    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        errors = {}
        if user_input is not None:
            user_input[CONF_CHILD] = user_input[CONF_CHILD].strip()
            if not user_input[CONF_CHILD] or self._name_taken(user_input[CONF_CHILD]):
                errors[CONF_CHILD] = "navn_brukt"
            else:
                return self.async_create_entry(title=user_input[CONF_CHILD], data={**start_amounts(self.hass.config.currency), **user_input})
        return self._child_form("user", user_input or {}, errors)

    # ---------- endre ----------
    def _save(self, changes: dict[str, Any]) -> SubentryFlowResult:
        sub = self._get_reconfigure_subentry()
        data = {**sub.data, **changes}
        return self.async_update_and_abort(self._get_entry(), sub, title=data[CONF_CHILD], data=data)

    def _now(self) -> dict[str, Any]:
        """Reglene som gjelder nå. Eldre oppsett har noen av dem bare i lagringen."""
        sub = self._get_reconfigure_subentry()
        mgr = self.hass.data.get(DOMAIN, {}).get("manager")
        kid = mgr.kids.get(sub.unique_id or sub.subentry_id) if mgr else None
        return {**DEFAULT_SETTINGS, **(kid.engine.settings if kid else {}), **sub.data}

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        time = ["tid"] if self._get_reconfigure_subentry().data.get(CONF_SCREEN_TIME, True) else []
        return self.async_show_menu(step_id="reconfigure", menu_options=["barnet", "penger", *time])

    async def async_step_barnet(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        errors = {}
        sub = self._get_reconfigure_subentry()
        if user_input is not None:
            user_input[CONF_CHILD] = user_input[CONF_CHILD].strip()
            if not user_input[CONF_CHILD] or self._name_taken(user_input[CONF_CHILD], sub.subentry_id):
                errors[CONF_CHILD] = "navn_brukt"
            else:
                return self._save({CONF_CHILD_NOTIFY: [], **user_input})
        return self._child_form("barnet", user_input or dict(sub.data), errors)

    async def async_step_penger(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        if user_input is not None:
            return self._save({**user_input, **{k: int(user_input[k]) for k in MONEY_NUMBERS}})
        return self.async_show_form(step_id="penger", data_schema=vol.Schema(_rule_fields(self._now(), MONEY_NUMBERS, MONEY_SWITCHES, self.hass.config.currency or "NOK")))

    async def async_step_tid(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        if user_input is not None:
            return self._save({**user_input, **{k: int(user_input[k]) for k in TIME_NUMBERS}})
        return self.async_show_form(step_id="tid", data_schema=vol.Schema(_rule_fields(self._now(), TIME_NUMBERS, TIME_SWITCHES)))


class ScreenFlow(ConfigSubentryFlow):
    """Legg til en skjerm, eller endre en som finnes. Først hva den er, så hvordan den skal stoppes."""

    def __init__(self) -> None:
        self._input: dict[str, Any] = {}

    @property
    def _current(self) -> dict[str, Any]:
        return dict(self._get_reconfigure_subentry().data) if self.source == SOURCE_RECONFIGURE else {}

    async def _guide(self) -> str:
        """Veiledningen for konsoller, på familiens språk."""
        mgr = self.hass.data.get(DOMAIN, {}).get("manager")
        return DOCS + ("KONSOLLER.md" if mgr is None or mgr.tr.lang in ("nb", "da") else "en/CONSOLES.md")

    async def _word(self, text: str) -> str:
        """Navnet på typen, på familiens språk."""
        mgr = self.hass.data.get(DOMAIN, {}).get("manager")
        return mgr.tr(text) if mgr else text

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        return await self._about("user", user_input)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        return await self._about("reconfigure", user_input)

    async def _about(self, step: str, user_input: dict[str, Any] | None) -> SubentryFlowResult:
        cur = self._current
        if user_input is not None:
            self._input = {CONF_NAME: "", CONF_CHILDREN: [], **user_input}
            self._input[CONF_NAME] = self._input[CONF_NAME].strip() or await self._word(KINDS[user_input[CONF_KIND]])
            return await (self.async_step_konsoll() if user_input[CONF_KIND] in KIND_INTEGRATIONS else self.async_step_styring())
        children = [s for s in self._get_entry().subentries.values() if s.subentry_type == SUBENTRY_CHILD]
        fields: dict[Any, Any] = {
            vol.Required(CONF_KIND, **({"default": cur[CONF_KIND]} if cur else {})): SelectSelector(SelectSelectorConfig(
                options=KIND_OPTIONS, mode=SelectSelectorMode.DROPDOWN)),
            vol.Optional(CONF_NAME, description={"suggested_value": cur.get(CONF_NAME, "")}): TextSelector(),
            vol.Required(CONF_FREE, default=cur.get(CONF_FREE, True)): BooleanSelector(),
        }
        if len(children) > 1:
            fields[vol.Optional(CONF_CHILDREN, default=cur.get(CONF_CHILDREN, []))] = SelectSelector(SelectSelectorConfig(
                options=[SelectOptionDict(value=s.unique_id or s.subentry_id, label=s.title) for s in children], multiple=True))
        return self.async_show_form(step_id=step, data_schema=vol.Schema(fields))

    def _finish(self, control: dict[str, Any]) -> SubentryFlowResult:
        data = {**self._input, **control}
        if self.source == SOURCE_RECONFIGURE:
            return self.async_update_and_abort(self._get_entry(), self._get_reconfigure_subentry(), title=data[CONF_NAME], data=data)
        return self.async_create_entry(title=data[CONF_NAME], data=data)

    async def async_step_konsoll(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Konsoller og Apple TV: velg enheten, så finner integrasjonen resten."""
        kind, cur, errors = self._input[CONF_KIND], self._current, {}
        if user_input is not None:
            device = user_input.get(CONF_DEVICE)
            if device and not device_complete(kind, device_entities(self.hass, kind, device)):
                errors[CONF_DEVICE] = "feil_enhet"
            else:
                return self._finish(user_input)
        taken = {s.data[CONF_DEVICE] for s in self._get_entry().subentries.values() if s.data.get(CONF_DEVICE)}
        now = user_input or cur
        device = now.get(CONF_DEVICE) or (None if now.get(CONF_OWN) else suggested_device(self.hass, kind, taken))
        fields: dict[Any, Any] = {
            vol.Optional(CONF_DEVICE, description={"suggested_value": device}): DeviceSelector(
                DeviceSelectorConfig(filter=[DeviceFilterSelectorConfig(integration=x) for x in KIND_INTEGRATIONS[kind]]))}
        if kind != NINTENDO:
            fields[vol.Required(CONF_GUARD, default=now.get(CONF_GUARD, False))] = BooleanSelector()
            fields[vol.Required(CONF_WAKE, default=now.get(CONF_WAKE, False))] = BooleanSelector()
        fields[vol.Required(CONF_OWN, default=now.get(CONF_OWN, False))] = BooleanSelector()
        return self.async_show_form(
            step_id="switch" if kind == NINTENDO else "konsoll", errors=errors, data_schema=vol.Schema(fields),
            description_placeholders={"skjerm": self._input[CONF_NAME], "guide": await self._guide()})

    async def async_step_switch(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        return await self.async_step_konsoll(user_input)

    async def async_step_styring(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Alt annet: velg det som skal slås av."""
        if user_input is not None:
            return self._finish({CONF_STOP: [], **user_input})
        cur = self._current
        return self.async_show_form(step_id="styring", data_schema=vol.Schema({
            vol.Optional(CONF_STOP, default=cur.get(CONF_STOP, [])): EntitySelector(EntitySelectorConfig(domain=STOP_DOMAINS, multiple=True)),
            vol.Required(CONF_WAKE, default=cur.get(CONF_WAKE, False)): BooleanSelector(),
            vol.Required(CONF_GUARD, default=cur.get(CONF_GUARD, False)): BooleanSelector(),
            vol.Required(CONF_REVERSE, default=cur.get(CONF_REVERSE, False)): BooleanSelector(),
            vol.Required(CONF_OWN, default=cur.get(CONF_OWN, False)): BooleanSelector(),
        }), description_placeholders={"skjerm": self._input[CONF_NAME], "guide": await self._guide()})
