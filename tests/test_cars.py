"""What becomes of a reading in Home Assistant."""

from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nio_mate.const import DOMAIN
from custom_components.nio_mate.diagnostics import async_get_config_entry_diagnostics

from .conftest import CAR_ID, CARS


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED


async def _next(hass: HomeAssistant) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=31))
    await hass.async_block_till_done(wait_background_tasks=True)


def _states(hass: HomeAssistant, car_id: str = CAR_ID) -> dict[str, Any]:
    """Return the states of a car by the key of the reading."""
    found = er.async_get(hass).entities.values()
    found = (entity for entity in found if entity.platform == DOMAIN)
    return {
        entity.unique_id.removeprefix(f"{car_id}_"): hass.states.get(entity.entity_id)
        for entity in found
        if entity.unique_id.startswith(car_id)
    }


def _device(hass: HomeAssistant, entry: MockConfigEntry, car_id: str = CAR_ID) -> Any:
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    return next(
        (device for device in devices if (DOMAIN, car_id) in device.identifiers), None
    )


async def test_every_reading_has_an_entity(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """The values are those of the example, in units Home Assistant knows."""
    answer(car)
    await _setup(hass, entry)
    states = _states(hass)
    said = {key: state.state for key, state in states.items()}
    expected = {
        "soc": "62.5",
        "range": "310",
        "actual_range": "270",
        "range_achieved": "87.1",
        "mileage": "15871",
        "state": "charging",
        "state_since": "2026-06-01T06:46:40+00:00",
        "charge_full_at": "2026-06-01T12:09:40+00:00",
        "geofence": "家附近充电站",
        "charging_power": "7.0",
        "tyre_front_left": "2.5",
        "tyre_temp_front_right": "23.0",
        "software_version": "2.4.0",
        "update_install": "57.0",
        # On is unlocked.
        "locked": "off",
        "charging": "on",
        "doors_open": "on",
        "trunk": "on",
        "door_front_left": "off",
        "window_front_left": "on",
        "window_rear_left": "off",
        # This window does not know, which is not closed.
        "window_rear_right": STATE_UNKNOWN,
        "update_download": STATE_UNKNOWN,
        "guard_mode": "on",
        "update_available": "on",
        "fetch_problem": "off",
        "awake": "off",
        "location": "not_home",
    }
    assert {key: said[key] for key in expected} == expected
    # A wheel that has not measured anything has no entity yet.
    assert "tyre_rear_left" not in said
    assert states["charging_power"].attributes["unit_of_measurement"] == "kW"
    place = states["location"].attributes
    assert (place["latitude"], place["longitude"]) == (31.2304, 121.4737)
    assert len(said) == 58

    device = _device(hass, entry)
    assert (device.name, device.model, device.sw_version) == (
        "NIO Mate ET5",
        "ET5",
        "2.4.0",
    )
    assert device.configuration_url == "http://192.168.1.10:17861"


async def test_later_readings_and_cars(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """New cars and readings appear on their own; a car that has left stays, without readings."""
    answer(car)
    await _setup(hass, entry)
    other = car | {"car_id": "f" * 24, "name": "ET7", "soc": 30}
    car["tyre_bar"]["rear_left"] = 2.3
    answer(car | {"soc": 63, "software_version": "2.5.0"}, other)
    await _next(hass)
    states = _states(hass)
    assert (states["soc"].state, states["tyre_rear_left"].state) == ("63", "2.3")
    assert _states(hass, "f" * 24)["soc"].state == "30"
    assert _device(hass, entry).sw_version == "2.5.0"

    answer(other)
    await _next(hass)
    assert _states(hass)["soc"].state == STATE_UNAVAILABLE
    assert _states(hass, "f" * 24)["soc"].state == "30"
    assert _device(hass, entry) is not None


async def test_the_server_is_away_for_a_while(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """Everything comes back on its own, and nobody is asked for a key."""
    answer(car)
    await _setup(hass, entry)
    answer(exc=TimeoutError())
    await _next(hass)
    assert _states(hass)["soc"].state == STATE_UNAVAILABLE
    assert not hass.config_entries.flow.async_progress()
    answer(car)
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=62))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert _states(hass)["soc"].state == "62.5"


async def test_an_expired_sign_in_is_said(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """A notice until somebody has signed in again. A paused car is the owner's wish."""
    answer(car | {"stopped": "login"})
    await _setup(hass, entry)
    issue = (DOMAIN, f"login_ended_{entry.entry_id}")
    issues = ir.async_get(hass)
    assert issues.async_get_issue(*issue).translation_placeholders == {
        "cars": "NIO Mate ET5"
    }
    problem = _states(hass)["fetch_problem"]
    assert (problem.state, problem.attributes["stopped"]) == ("on", "login")
    answer(car | {"stopped": "paused"})
    await _next(hass)
    assert issues.async_get_issue(*issue) is None
    problem = _states(hass)["fetch_problem"]
    assert (problem.state, problem.attributes["stopped"]) == ("off", "paused")


async def test_without_a_position(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """The owner keeps it to NIO Mate: no tracker that never knows anything."""
    nowhere = dict.fromkeys(("latitude", "longitude", "position_at", "geofence"))
    answer(car | nowhere)
    await _setup(hass, entry)
    states = _states(hass)
    assert "location" not in states
    assert states["geofence"].state == STATE_UNKNOWN


async def test_the_picture_is_loaded_once_per_version(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    hass_client: Any,
) -> None:
    """It goes through Home Assistant and keeps its time until there is another one."""
    answer(car)
    await _setup(hass, entry)
    client = await hass_client()

    async def look(content: bytes) -> str:
        webp = {"Content-Type": "image/webp"}
        aioclient_mock.get(f"{CARS}/{CAR_ID}/picture", content=content, headers=webp)
        picture = _states(hass)["picture"]
        got = await client.get(picture.attributes["entity_picture"])
        assert (got.status, got.content_type) == (200, "image/webp")
        assert await got.read() == content
        return picture.state

    first = await look(b"gold")
    asked = aioclient_mock.call_count
    await _next(hass)
    assert await look(b"gold") == first
    assert aioclient_mock.call_count == asked + 1, "only the cars were asked for"
    answer(car | {"picture": "another"})
    await _next(hass)
    await look(b"blue")


async def test_diagnostics_give_nobody_away(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """They are attached to public reports."""
    answer(car)
    await _setup(hass, entry)
    found = await async_get_config_entry_diagnostics(hass, entry)
    text = str(found)
    assert found["cars"][0]["soc"] == 62.5
    for private in (
        "nm_0123",
        "192.168",
        CAR_ID,
        "31.23",
        "121.47",
        "家附近",
        "NIO Mate ET5",
    ):
        assert private not in text, private
