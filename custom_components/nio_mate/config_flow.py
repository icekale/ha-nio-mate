"""Asks for the server and the key."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import NioMate, NioMateError, server_url
from .const import CONF_CARD_ONLY, DOMAIN

KEY = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
SERVER = vol.Schema(
    {vol.Required(CONF_URL): TextSelector(), vol.Required(CONF_API_KEY): KEY}
)
NEW_KEY = vol.Schema({vol.Required(CONF_API_KEY): KEY})


class NioMateConfigFlow(ConfigFlow, domain=DOMAIN):
    """Connects to one server."""

    VERSION = 1

    async def _try(
        self, given: dict[str, Any]
    ) -> tuple[dict[str, Any], dict[str, str]]:
        """Return what to keep, and what is wrong with it."""
        try:
            url = server_url(given[CONF_URL])
        except ValueError:
            return given, {CONF_URL: "invalid_url"}
        data = {CONF_URL: url, CONF_API_KEY: given[CONF_API_KEY].strip()}
        server = NioMate(async_get_clientsession(self.hass), url, data[CONF_API_KEY])
        try:
            cars = await server.cars()
        except NioMateError as err:
            field = CONF_API_KEY if err.key == "invalid_auth" else "base"
            return data, {field: err.key}
        return data, {} if cars else {"base": "no_cars"}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask how the cars arrive."""
        return self.async_show_menu(step_id="user", menu_options=["server", "card"])

    async def async_step_server(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Connect to a server."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input, errors = await self._try(user_input)
            if not errors:
                self._async_abort_entries_match({CONF_URL: user_input[CONF_URL]})
                return self.async_create_entry(title="NIO Mate", data=user_input)
        return self.async_show_form(
            step_id="server",
            data_schema=self.add_suggested_values_to_schema(SERVER, user_input),
            errors=errors,
        )

    async def async_step_card(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Only bring the card, for cars that arrive over MQTT."""
        if self._async_current_entries():
            return self.async_abort(reason="card_present")
        return self.async_create_entry(title="NIO Mate", data={CONF_CARD_ONLY: True})

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """The key does not work any more."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new key."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data, errors = await self._try({**entry.data, **user_input})
            if not errors:
                return self.async_update_reload_and_abort(entry, data=data)
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=NEW_KEY,
            errors=errors,
            description_placeholders={"url": entry.data[CONF_URL]},
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The server has moved."""
        entry = self._get_reconfigure_entry()
        if entry.data.get(CONF_CARD_ONLY):
            return self.async_abort(reason="nothing_to_change")
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input, errors = await self._try(user_input)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=user_input)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                SERVER, user_input or {CONF_URL: entry.data[CONF_URL]}
            ),
            errors=errors,
        )
