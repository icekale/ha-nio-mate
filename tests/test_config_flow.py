"""Adding the server, and what is said when that does not work."""

from collections.abc import Callable
from typing import Any

import pytest
from aiohttp import ClientConnectionError
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nio_mate.api import server_url
from custom_components.nio_mate.const import CONF_CARD_ONLY, DOMAIN

from .conftest import KEY, SERVER

GIVEN = {CONF_URL: "192.168.1.10", CONF_API_KEY: f" {KEY} "}


async def _start(hass: HomeAssistant, choice: str) -> dict[str, Any]:
    menu = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert menu["type"] is FlowResultType.MENU
    return await hass.config_entries.flow.async_configure(
        menu["flow_id"], {"next_step_id": choice}
    )


@pytest.mark.parametrize(
    ("text", "url"),
    [
        ("192.168.1.10", "http://192.168.1.10:17861"),
        ("nas.local:8080", "http://nas.local:8080"),
        (" http://192.168.1.10:17861/ ", "http://192.168.1.10:17861"),
        ("https://car.example.com/modules/index.html#stats", "https://car.example.com"),
        ("http://192.168.1.10", "http://192.168.1.10"),
    ],
)
def test_the_address_is_found_in_what_was_copied(text: str, url: str) -> None:
    """Only an address without http:// gets the usual port."""
    assert server_url(text) == url


async def test_a_server_is_added(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """The key goes along as the server wants it."""
    answer(car)
    form = await _start(hass, "server")
    done = await hass.config_entries.flow.async_configure(form["flow_id"], GIVEN)
    assert done["type"] is FlowResultType.CREATE_ENTRY
    assert done["data"] == {CONF_URL: SERVER, CONF_API_KEY: KEY}
    assert aioclient_mock.mock_calls[0][3] == {"Authorization": f"Bearer {KEY}"}

    form = await _start(hass, "server")
    again = await hass.config_entries.flow.async_configure(form["flow_id"], GIVEN)
    assert (again["type"], again["reason"]) == (
        FlowResultType.ABORT,
        "already_configured",
    )


@pytest.mark.parametrize(
    ("other", "errors"),
    [
        ({"status": 401, "json": {}}, {CONF_API_KEY: "invalid_auth"}),
        ({"status": 403, "json": {}}, {"base": "no_account"}),
        ({"status": 404, "json": {"error": "not_found"}}, {"base": "turned_off"}),
        # An older version shows its login page for everything it does not know.
        ({"status": 200, "text": "<html>"}, {"base": "too_old"}),
        ({"status": 200, "json": {"hello": 1}}, {"base": "too_old"}),
        ({"status": 500, "json": {}}, {"base": "cannot_connect"}),
        ({"exc": ClientConnectionError()}, {"base": "cannot_connect"}),
        ({"exc": TimeoutError()}, {"base": "cannot_connect"}),
        ({"json": {"cars": []}}, {"base": "no_cars"}),
    ],
)
async def test_what_went_wrong_is_said_and_can_be_put_right(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    other: dict[str, Any],
    errors: dict[str, str],
) -> None:
    """Each cause has a message of its own, and the form stays."""
    answer(**other)
    form = await _start(hass, "server")
    failed = await hass.config_entries.flow.async_configure(form["flow_id"], GIVEN)
    assert (failed["type"], failed["errors"]) == (FlowResultType.FORM, errors)
    answer(car)
    done = await hass.config_entries.flow.async_configure(form["flow_id"], GIVEN)
    assert done["type"] is FlowResultType.CREATE_ENTRY


async def test_something_that_is_no_address(hass: HomeAssistant) -> None:
    """Nothing is asked from anywhere."""
    form = await _start(hass, "server")
    given = GIVEN | {CONF_URL: "ftp://nas"}
    failed = await hass.config_entries.flow.async_configure(form["flow_id"], given)
    assert failed["errors"] == {CONF_URL: "invalid_url"}


async def test_only_the_card(hass: HomeAssistant) -> None:
    """For cars that arrive over MQTT; there is no second one."""
    done = await _start(hass, "card")
    assert done["type"] is FlowResultType.CREATE_ENTRY
    assert done["data"] == {CONF_CARD_ONLY: True}
    assert (await _start(hass, "card"))["reason"] == "card_present"


async def test_a_new_key(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """A key that was replaced brings up the question for the new one."""
    answer(status=401, json={})
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    (flow,) = hass.config_entries.flow.async_progress()
    assert flow["step_id"] == "reauth_confirm"
    answer(car)
    done = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {CONF_API_KEY: "nm_new"}
    )
    assert done["reason"] == "reauth_successful"
    assert entry.data == {CONF_URL: SERVER, CONF_API_KEY: "nm_new"}
    await hass.async_block_till_done()


async def test_the_server_moves(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """The entry and its entities stay."""
    json = {"Content-Type": "application/json"}
    for server in (SERVER, "http://192.168.1.20:17861"):
        url = f"{server}/home-assistant/cars"
        aioclient_mock.get(url, json={"cars": [car]}, headers=json)
    form = await entry.start_reconfigure_flow(hass)
    given = {CONF_URL: "192.168.1.20", CONF_API_KEY: KEY}
    done = await hass.config_entries.flow.async_configure(form["flow_id"], given)
    assert done["reason"] == "reconfigure_successful"
    assert entry.data[CONF_URL] == "http://192.168.1.20:17861"
    await hass.async_block_till_done()
